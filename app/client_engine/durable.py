"""A second, immediate copy of every client lead, outside Nova's disk (ADR-0033).

Render's free disk is wiped on a restart and the Drive snapshot is hourly, so
each client lead is also written to its own small Drive file the moment it is
stored or changed, before Meta is told it arrived. After a restart the files
are replayed over the restored database (`restore`).

Deleting a lead permanently removes its file and leaves a tombstone holding no
personal data (plus the opt-out entry, if the person had opted out), so an
older database snapshot cannot bring the person back.

Every method returns True (done), False (failed: retry, and tell the owner) or
None (no Drive configured, so there is no second copy at all).
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import logging

logger = logging.getLogger(__name__)

FOLDER = "OROVA_CLIENT_LEADS"


def record_key(intake_key: str) -> str:
    return hashlib.sha256((intake_key or "").encode()).hexdigest()[:32]


class NoCopy:
    """For the demo: nothing leaves the process."""

    async def save(self, lead: dict):
        return None

    async def delete(self, key: str, tombstone: dict):
        return None

    async def load(self):
        return []


class DriveCopy:
    def _open(self):
        from app.skills.vault_skill import _get_drive_service
        service = _get_drive_service()          # ValueError = not configured
        q = (f"name='{FOLDER}' and mimeType='application/vnd.google-apps.folder' "
             "and trashed=false")
        found = service.files().list(q=q, fields="files(id)").execute().get("files", [])
        if found:
            return service, found[0]["id"]
        meta = {"name": FOLDER, "mimeType": "application/vnd.google-apps.folder"}
        return service, service.files().create(body=meta, fields="id").execute()["id"]

    @staticmethod
    def _find(service, folder: str, name: str) -> list:
        q = f"'{folder}' in parents and name='{name}' and trashed=false"
        return service.files().list(q=q, fields="files(id)").execute().get("files", [])

    @staticmethod
    def _anywhere(service, folder: str, name: str) -> list:
        q = f"'{folder}' in parents and name='{name}'"
        return service.files().list(q=q, fields="files(id)").execute().get("files", [])

    @staticmethod
    def _media(data: dict):
        from googleapiclient.http import MediaIoBaseUpload
        raw = json.dumps(data, ensure_ascii=False, default=str).encode()
        return MediaIoBaseUpload(io.BytesIO(raw), mimetype="application/json")

    def _save(self, lead: dict):
        service, folder = self._open()
        key = record_key(lead["intake_key"])
        if self._find(service, folder, f"deleted_{key}.json"):
            return True                          # deleted: never write it back
        name = f"lead_{key}.json"
        old = self._find(service, folder, name)
        if old:
            service.files().update(fileId=old[0]["id"], media_body=self._media(lead)).execute()
        else:
            service.files().create(body={"name": name, "parents": [folder]},
                                   media_body=self._media(lead), fields="id").execute()
        return True

    def _delete(self, key: str, tombstone: dict):
        service, folder = self._open()
        name = f"deleted_{key}.json"
        if not self._find(service, folder, name):
            service.files().create(body={"name": name, "parents": [folder]},
                                   media_body=self._media(tombstone), fields="id").execute()
        # A permanent delete, not the bin: revisions go with it.
        for f in self._anywhere(service, folder, f"lead_{key}.json"):
            service.files().delete(fileId=f["id"]).execute()
        # Verified, not assumed: ask Drive again, the bin included.
        if self._anywhere(service, folder, f"lead_{key}.json"):
            logger.error("[CLIENT ENGINE] Lead copy is still in Drive after delete")
            return False
        return True

    def _load(self):
        service, folder = self._open()
        files, token = [], None
        while True:
            page = service.files().list(
                q=f"'{folder}' in parents and trashed=false", pageSize=1000, pageToken=token,
                fields="nextPageToken, files(id, name)").execute()
            files += page.get("files", [])
            token = page.get("nextPageToken")
            if not token:
                break
        out = []
        for f in files:
            kind, _, key = f["name"].removesuffix(".json").partition("_")
            data = json.loads(service.files().get_media(fileId=f["id"]).execute())
            out.append((kind, key, data))
        return out

    async def _run(self, fn, *args):
        try:
            return await asyncio.to_thread(fn, *args)
        except ValueError as e:
            if "No Google Drive credentials" in str(e):
                return None
            logger.error("[CLIENT ENGINE] Lead copy failed: ValueError")
            return False
        except Exception as e:
            logger.error(f"[CLIENT ENGINE] Lead copy failed: {type(e).__name__}")
            return False

    async def save(self, lead: dict):
        return await self._run(self._save, lead)

    async def delete(self, key: str, tombstone: dict):
        return await self._run(self._delete, key, tombstone)

    async def load(self):
        """[(kind, key, data)] for every tombstone and lead file; None or False
        when they can't be read."""
        return await self._run(self._load)
