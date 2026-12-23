import json
import logging
import os
import re

import azure.functions as func
from azure.core.exceptions import AzureError, HttpResponseError
from azure.storage.blob import BlobClient

from transform import InvalidClaims, transform

LIMIT = 5 * 1024 * 1024


def reply(data, status=200):
    return func.HttpResponse(json.dumps(data), status_code=status,
                             mimetype="application/json")


def process(mode, credentials):
    stage = "configuration"
    try:
        account = os.environ.get("LAKE_ACCOUNT", "")
        if not re.fullmatch(r"[a-z0-9]{3,24}", account):
            return reply({"error": "Check LAKE_ACCOUNT."}, 500)
        endpoint = f"https://{account}.blob.core.windows.net"
        reader, writer = credentials()
        destination = f"claims-{mode}.parquet"

        stage = "bronze read"
        with BlobClient(endpoint, "bronze", "claims.csv", credential=reader) as src:
            raw = src.download_blob(offset=0, length=LIMIT + 1).readall()
        if len(raw) > LIMIT:
            return reply({"error": "Sample exceeds 5 MiB."}, 413)

        stage = "transform"
        output, stats = transform(raw)
        stage = "silver write"
        with BlobClient(endpoint, "silver", destination, credential=writer) as dst:
            dst.upload_blob(output, overwrite=True)
        return reply({"mode": mode, "output": "silver/" + destination, **stats})
    except InvalidClaims as exc:
        return reply({"error": str(exc)}, 422)
    except KeyError:
        return reply({"error": "Check the two SAS app settings."}, 500)
    except HttpResponseError as exc:
        logging.warning("Storage stage %s failed with status %s", stage, exc.status_code)
        return reply({"stage": stage, "upstream_status": exc.status_code,
                      "error": "Check storage access, paths and networking."}, 502)
    except (AzureError, ValueError):
        logging.warning("Configuration or Azure failure at %s", stage)
        return reply({"stage": stage, "error": "Check credential and endpoint."}, 502)
