import os

from . import hot_reload
from .const import ICON_PATH
from .frontend import (
    async_register_custom_icons_frontend,
    async_register_urls,
    async_unregister_urls,
)


async def async_setup(hass, config):
    icon_dir = hass.config.path(ICON_PATH)
    if not os.path.exists(icon_dir):
        os.mkdir(icon_dir)

    await async_register_custom_icons_frontend(hass)
    return True


async def async_setup_entry(hass, entry):
    hot_reload.async_register(hass)
    await async_register_urls(hass)
    # An update that changed only loader.js or panel.js has no Python to reload: point
    # browsers at the new files as soon as it is downloaded.
    await hot_reload.async_setup_entry_done(hass, on_same_code=async_register_urls)
    return True


async def async_unload_entry(hass, entry):
    async_unregister_urls(hass)
    hot_reload.unload_entry_done(hass, entry)
    return True


async def async_remove_entry(hass, entry):
    return True
