"""Gives brAInharbor's chat models their settings in Open WebUI.

scripts/setup-webui.sh pipes this file into python3 inside the open-webui
container, so it needs no login and no API key. Arguments: one or more
MODEL_ID=BASE64_SYSTEM_PROMPT pairs.

Open WebUI sends a model's system prompt only from the model's own entry
(Admin Panel > Settings > Models); the "system" of DEFAULT_MODEL_PARAMS is
dropped. A model without an entry is also visible to administrators only.
So each model gets an entry, if it has none yet, with its system prompt and
read access for every user. An existing entry keeps its settings; it only
gets the system prompt when it has none, and read access for every user
when nobody but the administrators can use it (an entry that was saved in
the admin panel without sharing). Access given to users or groups is left
as it is. Checked with Open WebUI v0.13.4 and v0.13.5.

Prints one or two lines per model (created, updated, ok, kept, shared). Exit codes: 0 done,
3 no administrator account yet.
"""

import asyncio
import base64
import sys

EVERYONE_READ = [{"principal_type": "user", "principal_id": "*", "permission": "read"}]


async def main() -> int:
    from open_webui.models.access_grants import AccessGrants
    from open_webui.models.models import ModelForm, Models
    from open_webui.models.users import Users

    admin = await Users.get_super_admin_user()
    if admin is None:
        print("no administrator account yet")
        return 3

    for arg in sys.argv[1:]:
        model_id, _, encoded = arg.partition("=")
        system = base64.b64decode(encoded).decode("utf-8")
        entry = await Models.get_model_by_id(model_id)
        if entry is None:
            form = ModelForm(
                id=model_id,
                name=model_id.removesuffix(":latest"),
                meta={},
                params={"system": system},
                access_grants=EVERYONE_READ,
            )
            await Models.insert_new_model(form, admin.id)
            print(f"created  {model_id}")
            continue

        params = entry.params.model_dump()
        if params.get("system") == system:
            print(f"ok       {model_id}")
        elif params.get("system"):
            print(f"kept     {model_id} (has its own system prompt)")
        else:
            params["system"] = system
            # access_grants=None leaves the entry's access as it is.
            form = ModelForm(
                id=entry.id,
                base_model_id=entry.base_model_id,
                name=entry.name,
                meta=entry.meta.model_dump(),
                params=params,
                access_grants=None,
            )
            await Models.update_model_by_id(entry.id, form)
            print(f"updated  {model_id}")
        if not entry.access_grants:
            await AccessGrants.set_access_grants("model", entry.id, EVERYONE_READ)
            print(f"shared   {model_id} (every user can use it now)")
    return 0


sys.exit(asyncio.run(main()))
