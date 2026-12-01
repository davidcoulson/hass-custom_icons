"""The loader and panel URLs follow the files on disk, without a Home Assistant restart."""

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, DATA_PANELS
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import issue_registry as ir

DOMAIN = "custom_icons"


def loaders(hass) -> list[str]:
    return [u for u in hass.data[DATA_EXTRA_MODULE_URL].urls if u.startswith("/custom_icons/main.js")]


def panel(hass) -> str:
    return hass.data[DATA_PANELS]["custom_icons-config"].config["_panel_custom"]["module_url"]


async def test_reload_code_runs_new_python_and_points_at_the_new_loader(hass, entry, code) -> None:
    (loader,) = loaders(hass)
    assert "?v=" in loader
    old_panel = panel(hass)

    code("loader.js", "// a newer build\n")
    code("const.py", 'DOMAIN = "custom_icons"\nICON_PATH = "custom_icons"\nEDITED = True\n')
    await hass.services.async_call(DOMAIN, "reload_code", {}, blocking=True)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
    import custom_components.custom_icons.const as const

    assert const.EDITED
    (new,) = loaders(hass)  # the old URL is gone, not left beside the new one
    assert new != loader
    assert panel(hass) == old_panel  # panel.js did not change


async def test_a_frontend_only_update_needs_no_reload_at_all(hass, entry, code) -> None:
    (loader,) = loaders(hass)
    old_panel = panel(hass)

    # What the Marketplace does after downloading an update: new files, then the repair.
    code("loader.js", "// a newer build\n")
    code("panel.js", "// a newer panel\n")
    ir.async_create_issue(
        hass,
        "marketplace",
        "restart_required_123_tags/v9.9.9",
        is_fixable=True,
        issue_domain=DOMAIN,
        severity=ir.IssueSeverity.WARNING,
        translation_key="restart_required",
    )
    await hass.async_block_till_done()

    assert not [i for (d, i) in ir.async_get(hass).issues if d == "marketplace"]
    (new,) = loaders(hass)
    assert new != loader
    assert panel(hass) != old_panel


async def test_the_reload_button_keeps_one_loader_and_the_panel(hass, entry) -> None:
    before = loaders(hass), panel(hass)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert (loaders(hass), panel(hass)) == before
