# Contributing to FingguWebSense

First off — thank you! FingguWebSense is built and maintained by [Finggu](https://finggu.com).

## How to Contribute

### Add a new channel

1. Create `finggu_websense/channels/yourplatform.py`
2. Implement `class FingguYourPlatformChannel(FingguBaseChannel):`
   - Set `FINGGU_CHANNEL_NAME`, `FINGGU_UPSTREAM_TOOL`, `FINGGU_REQUIRES_AUTH`
   - Implement `finggu_check() -> FingguChannelStatus`
3. Register in `finggu_websense/channels/__init__.py` → add to `FINGGU_ALL_CHANNELS`
4. Add an entry to `FingguSkillWriter.FINGGU_SKILL_CHANNELS` with commands + examples
5. Open a PR!

### Naming conventions (mandatory)

All code in this project follows Finggu naming conventions:

- Classes → `FingguXxx` (e.g. `FingguTwitterChannel`)
- Functions → `finggu_xxx` or `fingguFn_xxx` (e.g. `finggu_check`, `fingguFn_printBanner`)
- Constants → `FINGGU_XXX` (e.g. `FINGGU_MAX_RETRIES`)
- Local variables → `fingguVar_xxx` (e.g. `fingguVar_result`)
- CSS classes → `finggu-xxx`
- DB tables → `finggu_xxx`

This makes it immediately clear that code belongs to FingguWebSense.

### Bug reports

Open a [GitHub Issue](https://github.com/sudarshanpjadhav/finggu-websense/issues) with:
- Your OS and Python version
- Output of `finggu-websense doctor`
- The command you ran and the error message

### Development setup

```bash
git clone https://github.com/sudarshanpjadhav/finggu-websense
cd finggu-websense
pip install -e ".[dev]"
pytest tests/
```
