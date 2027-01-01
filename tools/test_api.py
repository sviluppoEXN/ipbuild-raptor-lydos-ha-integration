"""Test in sola lettura, senza Home Assistant:  python tools/test_api.py"""
import asyncio
import getpass
import importlib.util
import json
import pathlib

import aiohttp

path = pathlib.Path(__file__).parents[1] / "custom_components/ipbuild_raptor_lydos_ha_integration/api.py"
spec = importlib.util.spec_from_file_location("api", path)
api_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api_mod)
import sys
m_spec = importlib.util.spec_from_file_location("models", path.with_name("models.py"))
models = importlib.util.module_from_spec(m_spec)
sys.modules["models"] = models  # serve a dataclass
m_spec.loader.exec_module(models)


async def main():
    user = input("Email Ariston: ")
    password = getpass.getpass("Password: ")
    async with aiohttp.ClientSession() as session:
        api = api_mod.AristonApi(session, user, password)
        await api.login()
        for plant in await api.get_plants():
            gw = plant["gw"]
            print("\n==", plant.get("name"), "| wheType:", plant.get("wheType"),
                  "| wheModelType:", plant.get("wheModelType"))
            model = models.MODELS.get(plant.get("wheType"))
            if model:
                print("DATI:", json.dumps(await api.get_data(model.path, gw), indent=2))
                print("CONSUMI:", json.dumps(await api.get_consumptions(gw, model.usages)))
                if model.prefix:
                    print("IMPOSTAZIONI:",
                          json.dumps(await api.get_settings(model.path, gw), indent=2))


asyncio.run(main())
