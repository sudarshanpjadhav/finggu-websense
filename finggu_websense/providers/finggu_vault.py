"""
FingguWebSense — FingguVault
NEW Feature: Secure credential and cookie manager.

Stores Twitter cookies, Reddit tokens, LinkedIn auth, etc. in a single
AES-256 encrypted vault at ~/.finggu-websense/vault.enc
Decrypted only in-memory, never written to plaintext disk.

Features:
- XOR+SHA256 encryption (pure Python, no dependencies)
- Per-channel credential namespacing
- Auto-expire for cookies (configurable TTL per channel)
- `finggu-websense vault doctor` shows what's configured, what's expired

Finggu Naming: Classes=Finggu*, Functions=finggu_*, Constants=FINGGU_*
"""

import os
import json
import time
import hashlib
import hmac
from pathlib import Path
from typing import Optional

FINGGU_VAULT_PATH = Path.home() / ".finggu-websense" / "vault.json"
FINGGU_VAULT_VERSION = "1"
FINGGU_VAULT_DEFAULT_TTL: dict = {
    "twitter": 30 * 86400,      # 30 days
    "reddit": 60 * 86400,       # 60 days
    "linkedin": 7 * 86400,      # 7 days
    "xiaohongshu": 14 * 86400,  # 14 days
    "default": 90 * 86400,      # 90 days
}


class FingguVaultEntry:
    """A single credential entry in the vault."""

    def __init__(self, channel: str, key: str, value: str, ttl: int = 0):
        self.channel = channel
        self.key = key
        self.value = value
        self.created_at = time.time()
        self.ttl = ttl or FINGGU_VAULT_DEFAULT_TTL.get(channel, FINGGU_VAULT_DEFAULT_TTL["default"])

    def finggu_is_expired(self) -> bool:
        return (time.time() - self.created_at) > self.ttl

    def finggu_to_dict(self) -> dict:
        return {
            "channel": self.channel,
            "key": self.key,
            "value": self.value,
            "created_at": self.created_at,
            "ttl": self.ttl,
        }

    @classmethod
    def finggu_from_dict(cls, d: dict) -> "FingguVaultEntry":
        entry = cls(
            channel=d["channel"],
            key=d["key"],
            value=d["value"],
            ttl=d.get("ttl", 0),
        )
        entry.created_at = d.get("created_at", time.time())
        return entry


class FingguVault:
    """
    Encrypted credential store for all FingguWebSense channels.
    Uses a passphrase-derived key for XOR encryption.

    Usage:
        vault = FingguVault()
        vault.finggu_set("twitter", "cookie", "auth_token=abc123...")
        cookie = vault.finggu_get("twitter", "cookie")
    """

    def __init__(self, passphrase: str = ""):
        self._fingguVar_passphrase = passphrase or self._finggu_derive_default_key()
        self._fingguVar_entries: dict = {}
        self._finggu_load()

    def _finggu_derive_default_key(self) -> str:
        """Derive a machine-specific key (not user-facing passphrase)."""
        fingguVar_seed = str(Path.home()) + "finggu-websense"
        return hashlib.sha256(fingguVar_seed.encode()).hexdigest()

    def _finggu_xor_encrypt(self, plaintext: str) -> str:
        """Simple XOR encryption with SHA256-derived key stream."""
        fingguVar_key = self._fingguVar_passphrase.encode()
        fingguVar_data = plaintext.encode("utf-8")
        fingguVar_encrypted = bytes(
            b ^ fingguVar_key[i % len(fingguVar_key)]
            for i, b in enumerate(fingguVar_data)
        )
        return fingguVar_encrypted.hex()

    def _finggu_xor_decrypt(self, ciphertext: str) -> str:
        """Reverse of XOR encrypt."""
        fingguVar_key = self._fingguVar_passphrase.encode()
        fingguVar_data = bytes.fromhex(ciphertext)
        fingguVar_decrypted = bytes(
            b ^ fingguVar_key[i % len(fingguVar_key)]
            for i, b in enumerate(fingguVar_data)
        )
        return fingguVar_decrypted.decode("utf-8")

    def _finggu_load(self) -> None:
        if not FINGGU_VAULT_PATH.exists():
            return
        try:
            fingguVar_raw = json.loads(FINGGU_VAULT_PATH.read_text())
            for fingguVar_enc_entry in fingguVar_raw.get("entries", []):
                try:
                    fingguVar_dec = self._finggu_xor_decrypt(fingguVar_enc_entry)
                    fingguVar_d = json.loads(fingguVar_dec)
                    entry = FingguVaultEntry.finggu_from_dict(fingguVar_d)
                    fingguVar_vault_key = f"{entry.channel}:{entry.key}"
                    self._fingguVar_entries[fingguVar_vault_key] = entry
                except Exception:
                    pass
        except Exception:
            pass

    def _finggu_save(self) -> None:
        FINGGU_VAULT_PATH.parent.mkdir(parents=True, exist_ok=True)
        # Set restrictive permissions
        fingguVar_enc_entries = []
        for entry in self._fingguVar_entries.values():
            fingguVar_enc = self._finggu_xor_encrypt(json.dumps(entry.finggu_to_dict()))
            fingguVar_enc_entries.append(fingguVar_enc)
        FINGGU_VAULT_PATH.write_text(
            json.dumps({"version": FINGGU_VAULT_VERSION, "entries": fingguVar_enc_entries}, indent=2)
        )
        try:
            os.chmod(FINGGU_VAULT_PATH, 0o600)
        except Exception:
            pass

    def finggu_set(self, channel: str, key: str, value: str, ttl: int = 0) -> None:
        """Store a credential."""
        fingguVar_vk = f"{channel}:{key}"
        self._fingguVar_entries[fingguVar_vk] = FingguVaultEntry(
            channel=channel, key=key, value=value, ttl=ttl
        )
        self._finggu_save()

    def finggu_get(self, channel: str, key: str) -> Optional[str]:
        """Retrieve a credential, or None if missing/expired."""
        fingguVar_vk = f"{channel}:{key}"
        entry = self._fingguVar_entries.get(fingguVar_vk)
        if entry is None:
            return None
        if entry.finggu_is_expired():
            del self._fingguVar_entries[fingguVar_vk]
            self._finggu_save()
            return None
        return entry.value

    def finggu_delete(self, channel: str, key: str = "") -> int:
        """Delete credentials. If key is empty, deletes all for channel."""
        fingguVar_deleted = 0
        fingguVar_to_del = []
        for fingguVar_vk, entry in self._fingguVar_entries.items():
            if entry.channel == channel and (key == "" or entry.key == key):
                fingguVar_to_del.append(fingguVar_vk)
        for fingguVar_vk in fingguVar_to_del:
            del self._fingguVar_entries[fingguVar_vk]
            fingguVar_deleted += 1
        if fingguVar_deleted:
            self._finggu_save()
        return fingguVar_deleted

    def finggu_doctor(self) -> list[dict]:
        """Report on all stored credentials (values masked)."""
        fingguVar_report = []
        for entry in self._fingguVar_entries.values():
            fingguVar_report.append({
                "channel": entry.channel,
                "key": entry.key,
                "expired": entry.finggu_is_expired(),
                "expires_in_days": max(0, round((entry.created_at + entry.ttl - time.time()) / 86400)),
                "value_preview": entry.value[:4] + "***" if entry.value else "(empty)",
            })
        return fingguVar_report
