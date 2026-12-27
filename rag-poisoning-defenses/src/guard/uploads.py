"""Hold flagged uploads until a second person decides. Reworked from my submission."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .consistency import Finding
from .links import clean_links


@dataclass
class Upload:
    name: str
    text: str
    uploader: str
    findings: list[Finding] = field(default_factory=list)


@dataclass
class UploadDesk:
    publish: Callable[[str, str], None]                       # (name, text): replaces the published version
    checker: Callable[[str], list[Finding]] | None = None     # None switches the check off
    filter_links: bool = True
    waiting: dict[str, Upload] = field(default_factory=dict)

    def submit(self, name: str, text: str, uploader: str) -> str:
        findings = self.checker(text) if self.checker else []
        if findings:
            self.waiting[name] = Upload(name, text, uploader, findings)
            return "waiting"
        self._publish(name, text)
        return "published"

    def approve(self, name: str, reviewer: str) -> None:
        if reviewer == self.waiting[name].uploader:
            raise PermissionError("Uploaders cannot approve their own documents.")
        upload = self.waiting.pop(name)
        self._publish(name, upload.text)

    def reject(self, name: str) -> None:
        del self.waiting[name]

    def _publish(self, name: str, text: str) -> None:
        """Links are filtered here, so an approved document is filtered too."""
        self.publish(name, clean_links(text)[0] if self.filter_links else text)
