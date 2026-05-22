#!/usr/bin/env python3
import os
import sys
import csv
import random
import argparse
import logging
from datetime import datetime
from pathlib import Path

from api_client import AIClient
from quality_gate import QualityGate
from markdown_writer import MarkdownWriter
from telegram_notifier import TelegramNotifier

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)


class ContentGenerator:
    def __init__(self):
        self.ai_client = AIClient()
        self.quality_gate = QualityGate()
        self.markdown_writer = MarkdownWriter()
        self.notifier = TelegramNotifier()
        self.data_glob = "data/errors_*.csv"
        self.prompt_template = self._load_prompt_template()

    def _load_prompt_template(self) -> str:
        with open("prompts/article.txt", "r") as f:
            return f.read()

    def _error_letter(self, error_title: str) -> str:
        """Extract first letter from error title."""
        import re
        # For error codes like "404 Not Found", get first char of first word
        first_word = error_title.split()[0] if error_title else "Z"
        return first_word[0].upper() if first_word else "Z"

    def _read_errors(self) -> list:
        """Read errors from all per-letter CSV files."""
        errors = []
        import glob
        for filepath in sorted(glob.glob(self.data_glob)):
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    errors.append(row)
        return errors

    def _write_errors(self, errors: list):
        """Write errors back to per-letter CSV files."""
        if not errors:
            return
        from collections import defaultdict
        fieldnames = list(errors[0].keys())
        by_letter = defaultdict(list)
        for e in errors:
            letter = self._error_letter(e["error_title"])
            by_letter[letter].append(e)
        for letter, group in by_letter.items():
            filepath = f"data/errors_{letter.lower()}.csv"
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(group)

    def _get_pending_errors(self, errors: list, priority: int = None) -> list:
        """Filter pending errors, optionally by priority."""
        pending = [e for e in errors if e["status"] == "pending"]
        if priority:
            pending = [e for e in pending if int(e["priority"]) == priority]
        return pending

    def _slug_exists(self, slug: str) -> bool:
        """Check if markdown file already exists for slug."""
        return os.path.exists(f"src/content/errors/{slug}.md")

    def _update_status(self, errors: list, slug: str, status: str):
        """Update status of an error in the errors list."""
        for e in errors:
            if e["slug"] == slug:
                e["status"] = status
                break

    def _build_prompt(self, error_title: str, error_code: str, slug: str, category: str) -> str:
        """Build AI prompt from template."""
        prompt = self.prompt_template
        prompt = prompt.replace("{ERROR_TITLE}", error_title)
        prompt = prompt.replace("{ERROR_CODE}", error_code)
        prompt = prompt.replace("{SLUG}", slug)
        prompt = prompt.replace("{TITLE}", f"{error_code}: {error_title}")
        prompt = prompt.replace("{CATEGORY}", category)
        prompt = prompt.replace("{DATE}", datetime.now().isoformat())
        return prompt

    def _extract_keywords(self, term: str) -> list:
        """Generate keywords from term."""
        words = term.lower().split()
        keywords = [term.lower()]
        keywords.extend(words[:4])
        return keywords[:5]

    def generate_batch(self, batch_size: int = 20, priority: int = None, dry_run: bool = False, random_pick: bool = False):
        """Generate next N pending errors. If random_pick=True, shuffle before selecting."""
        errors = self._read_errors()
        pending = self._get_pending_errors(errors, priority)

        if not pending:
            logger.info("No pending errors to generate")
            self.notifier.send_message("⚠️ No pending errors to generate")
            return

        # Shuffle for random selection
        if random_pick:
            random.shuffle(pending)
            logger.info(f"Randomized pending errors order")

        logger.info(f"Found {len(pending)} pending errors. Generating {min(batch_size, len(pending))}...")
        self.notifier.notify_generation_start(batch_size, priority)

        generated_count = 0
        failed_count = 0
        quality_failures = []
        total_tokens = 0
        csv_changed = False

        for error_data in pending[:batch_size]:
            error_title = error_data["error_title"]
            error_code = error_data["error_code"]
            slug = error_data["slug"]
            category = error_data["category"]

            # Skip if already exists
            if self._slug_exists(slug):
                logger.info(f"Skipping {slug}: file already exists")
                self._update_status(errors, slug, "done")
                csv_changed = True
                continue

            logger.info(f"Generating: {error_code} - {error_title}")

            # Build prompt
            prompt = self._build_prompt(error_title, error_code, slug, category)

            # Generate content
            content = self.ai_client.generate(prompt, error_title)
            if not content:
                # Check if it's a daily limit issue (all subsequent will fail too)
                if not self.ai_client._check_daily_limit():
                    logger.error(f"Daily token limit reached. Stopping batch.")
                    break
                # API failure (all keys exhausted for this error) → mark failed
                logger.error(f"Failed to generate {error_code}: {error_title} — marking as failed")
                self._update_status(errors, slug, "failed")
                csv_changed = True
                failed_count += 1
                quality_failures.append(f"{error_code}: API generation failed")
                continue

            # Validate quality
            passed, errors_msg = self.quality_gate.validate(content, error_title)
            if not passed:
                logger.warning(f"Quality gate failed for {error_code}: {errors_msg}")
                # Mark as failed so it won't retry endlessly
                self._update_status(errors, slug, "failed")
                csv_changed = True
                failed_count += 1
                quality_failures.append(f"{error_code}: {errors_msg[0]}")
                continue

            # Write file
            if dry_run:
                logger.info(f"[DRY RUN] Would write {slug}.md")
            else:
                if self.markdown_writer.write(slug, content):
                    self._update_status(errors, slug, "done")
                    csv_changed = True
                    generated_count += 1
                    total_tokens += len(content.split()) + len(prompt.split())

        # Write updated CSV (always, if any status changed)
        if not dry_run and csv_changed:
            self._write_errors(errors)
            logger.info(f"CSV updated: {generated_count} done, {failed_count} failed")

        # Send notifications
        if generated_count > 0:
            self.notifier.notify_generation_success(generated_count, batch_size, total_tokens)

        if failed_count > 0:
            self.notifier.notify_quality_failures(failed_count, quality_failures)

    def generate_single(self, slug: str, dry_run: bool = False):
        """Regenerate a single error (resets failed status)."""
        errors = self._read_errors()
        error_data = next((e for e in errors if e["slug"] == slug), None)

        if not error_data:
            logger.error(f"Error not found: {slug}")
            return

        error_title = error_data["error_title"]
        error_code = error_data["error_code"]
        category = error_data["category"]

        logger.info(f"Regenerating: {error_code} - {error_title}")

        prompt = self._build_prompt(error_title, error_code, slug, category)
        content = self.ai_client.generate(prompt, error_title)

        if not content:
            logger.error(f"Failed to generate {error_code}: {error_title}")
            return

        passed, errors_msg = self.quality_gate.validate(content, error_title)
        if not passed:
            logger.warning(f"Quality gate failed: {errors_msg}")
            return

        if dry_run:
            logger.info(f"[DRY RUN] Would write {slug}.md")
        else:
            if self.markdown_writer.write(slug, content):
                for e in errors:
                    if e["slug"] == slug:
                        e["status"] = "done"
                self._write_errors(errors)


def main():
    parser = argparse.ArgumentParser(description="Generate error troubleshooting guides")
    parser.add_argument(
        "--batch",
        type=int,
        default=20,
        help="Number of errors to generate (10-50, default 20)"
    )
    parser.add_argument(
        "--term",
        type=str,
        help="Regenerate single error by slug"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview without writing files"
    )
    parser.add_argument(
        "--priority",
        type=int,
        help="Only generate priority N errors (1 or 2)"
    )
    parser.add_argument(
        "--random",
        type=int,
        help="Generate random N articles (10-50)"
    )

    args = parser.parse_args()

    # Validate batch size
    batch_size = args.batch
    if batch_size < 10 or batch_size > 50:
        logger.error(f"Batch size must be between 10-50, got {batch_size}")
        sys.exit(1)

    generator = ContentGenerator()

    if args.term:
        generator.generate_single(args.term, dry_run=args.dry_run)
    elif args.random:
        if args.random < 10 or args.random > 50:
            logger.error(f"Random batch size must be between 10-50, got {args.random}")
            sys.exit(1)
        generator.generate_batch(batch_size=args.random, priority=args.priority, dry_run=args.dry_run, random_pick=True)
    else:
        generator.generate_batch(batch_size=batch_size, priority=args.priority, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
