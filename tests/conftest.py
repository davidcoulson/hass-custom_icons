import sys

# The tests rewrite files within a second; a cached .pyc keyed on mtime could hide the change.
sys.dont_write_bytecode = True

from pathlib import Path  # noqa: E402

import pytest  # noqa: E402
from pytest_homeassistant.common import MockConfigEntry  # noqa: E402

DOMAIN = "custom_icons"
PACKAGE = Path(__file__).parents[1] / "custom_components" / DOMAIN


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def code():
    """Rewrite the integration's files during a test; they are put back afterwards."""
    saved: dict[Path, bytes] = {}

    def write(name: str, text: str) -> None:
        path = PACKAGE / name
        saved.setdefault(path, path.read_bytes())
        path.write_text(text)

    yield write
    for path, data in saved.items():
        path.write_bytes(data)
    # A reload in the test imported the edited code; the next test must import the restored files.
    for name in [m for m in sys.modules if m.startswith(f"custom_components.{DOMAIN}")]:
        del sys.modules[name]


@pytest.fixture
async def entry(hass, hass_client, tmp_path):  # hass_client: http without a real port
    # The integration finds its own files and its icon folder through the config directory.
    hass.config.config_dir = str(tmp_path)
    (tmp_path / "custom_components").symlink_to(PACKAGE.parent, target_is_directory=True)
    entry = MockConfigEntry(domain=DOMAIN, title="Custom Icons", data={"local": True})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry
