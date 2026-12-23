# Azure Functions with Python, pandas and Azure Data Lake Storage

Build an HTTP function that greets a caller. Then build two insurance claims processors. Both read the same CSV from Bronze, clean it, aggregate it in pandas and publish Parquet to Silver. One uses two scoped SAS tokens. The other uses the Function App's system-assigned managed identity.

| Function | Method and route | Expected result |
|---|---|---|
| Hello | GET or POST /api/hello | A greeting containing the supplied name |
| ClaimsSas | POST /api/claims/sas | silver/claims-sas.parquet |
| ClaimsIdentity | POST /api/claims/identity | silver/claims-identity.parquet |

**How to use this guide.** For the full build, create an empty working folder and copy each block into the named file. For a ready-to-run project, open the folder containing this README. The files already contain the final code. Skip file creation and the instruction to append imports. Still create your private settings, Azure resources and permissions. Use synthetic records only.

## Before the demo — check the supplied project

Open PowerShell with your Python 3.12 environment active. Use `python` on this machine. If your checkout is elsewhere, replace the directory below.

### Install the Python dependencies

```powershell
Set-Location C:\Course\DataEng\day15-azure\05-azure-functions
python --version
python -c "import sys; print(sys.executable)"
python -m pip install -r requirements.txt
python -c "import azure.functions, azure.identity, azure.storage.blob, pandas, pyarrow; print('Imports OK')"
```

Confirm the executable belongs to the environment you intend to use in VS Code. The requirements include Azure Functions, Azure Identity, Azure Blob Storage, pandas and PyArrow. Installing packages may require internet access.

### Run the offline claims demo

With pandas and PyArrow installed, you can run these tests even if the Azure tools are unavailable.

```powershell
Set-Location C:\Course\DataEng\day15-azure\05-azure-functions
python -m unittest discover -s tests -v
```

Look for **Ran 3 tests** followed by **OK**. The tests read the sample CSV, check invalid rows and a batch with no approvals, and read the generated Parquet bytes back into pandas. The sample has seven rows, six unique claims and **300,000 approved cents**. These checks run locally without credentials. They leave Azure authentication, storage permissions and deployment untested.

### Check the tools for the live demo

| Component | How to check | Needed for |
|---|---|---|
| Azure Functions Core Tools v4 | `func --version` | Starting the local host and publishing the app |
| Azure CLI | `az version` | Signing in, selecting a subscription and running the CLI commands |
| Azure Identity and Functions Python packages | Look for `Imports OK` above | Loading the Python handlers |
| Azurite | `azurite --version` for the command-line installation, or **Azurite: Start** in the VS Code command palette | Emulating local host storage |

If a command is missing, follow the installation links in section 2 and reopen PowerShell. The VS Code Azurite extension works without the standalone command. Choose one way to start the emulator so the two instances do not compete for the same ports.

If you already installed the dependencies in your active environment, keep using it. For the supplied project, create the private settings file as described in section 2 and skip creating another environment.

## 1. Understand what runs where

A **Function App** is the Azure resource that hosts functions together. It supplies configuration, deployment, compute and an identity. A **function** is a Python handler invoked by a trigger. An **HTTP trigger** receives a request and sends a response. The Python v2 model uses decorators on ordinary functions. The host discovers them through `function_app.py`.

```text
PowerShell client  ── HTTP + function key ──► Function App
                                              ├── Hello → text
                                              ├── ClaimsSas → SAS tokens
                                              └── ClaimsIdentity → Entra token
                                                        │
                    ┌───────────────────────────────────┘
                    ▼
          bronze/claims.csv → pandas → PyArrow → silver/claims-<mode>.parquet
```

There are three independent access decisions. A **function key** lets a caller invoke a deployed endpoint. **Host storage** supports the Functions runtime. **Lake credentials** let the Python handler read and write data. Creating the Function App does not automatically authorize it to use the lake.

The two claims handlers are separate Python modules and endpoints. They share an app, its settings and its identity. This makes comparison simple, but code in the same app shares a trust boundary. Use separate Function Apps when teams or permissions must be isolated.

## 2. Prepare a Python project on Windows

Use PowerShell, VS Code, Python 3.12 x64, [Azure Functions Core Tools v4](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local), [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli-windows) and [Azurite](https://learn.microsoft.com/en-us/azure/storage/common/storage-install-azurite). Install the VS Code **Azurite** extension for the local storage emulator. Install the Microsoft Python extension and select the project virtual environment as interpreter.

Check the tools in a fresh PowerShell terminal with Python 3.12 active. Each command should report a version.

```powershell
python --version
func --version
az version
```

For the copy-along path, create a fresh project folder. For the supplied project, open it directly in VS Code and skip this block.

```powershell
New-Item -ItemType Directory -Path claims-functions
Set-Location claims-functions
code .
```

Run all remaining project commands from the folder containing `host.json`. In VS Code's Explorer, use **New File** to create the following files at the project root. The copied project should look like this once complete.

```text
claims-functions/
├── function_app.py
├── claims_sas.py
├── claims_identity.py
├── pipeline.py
├── transform.py
├── verify.py
├── requirements.txt
├── host.json
├── local.settings.json       private, local only
├── .funcignore
├── .gitignore
└── sample/
    └── claims.csv
```

### Create the configuration files

**Copy into `host.json`**

```json
{
  "version": "2.0"
}
```

The host file's schema version is 2.0. Use the Functions v4 runtime. These are different version numbers.

**Copy into `requirements.txt`**

```text
azure-functions>=1.21,<2
azure-identity>=1.19,<2
azure-storage-blob>=12.23,<13
pandas==2.2.3
pyarrow==23.0.1
```

**Copy into `.gitignore`**

```text
local.settings.json
.env*
.venv/
__pycache__/
.python_packages/
*.parquet
.azurite/
__azurite*
__blobstorage__/
__queuestorage__/
```

**Copy into `.funcignore`**

```text
.git/
.venv/
.python_packages/
__pycache__/
local.settings*.json
.env*
tests/
sample/
README.md
*.parquet
*.csv
verify.py
.azurite/
__azurite*
__blobstorage__/
__queuestorage__/
```

The Git ignore file protects local settings from source control. The Functions ignore file excludes local settings, virtual environments and sample data from deployment. Keep actual tokens out of source files, shared terminals and screenshots.

**Create `local.settings.json`** by copying the block below. In the supplied project, copy `local.settings.example.json` to `local.settings.json`. Leave the placeholder and both empty credentials until section 7.

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "LAKE_ACCOUNT": "replacewithaccountname",
    "BRONZE_SAS": "",
    "SILVER_SAS": ""
  }
}
```

Create a virtual environment and install the dependencies. If activation is restricted, select the virtual environment in VS Code or use its Python executable directly. Do not change organizational execution policies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -c "import azure.functions, azure.identity, azure.storage.blob, pandas, pyarrow; print('Imports OK')"
```

## 3. Build Hello World with arguments

**Create `function_app.py` and paste the following.** In the copy-along path this is the entire file for now. The ready-made file already registers the other handlers too.

```python
import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.function_name(name="Hello")
@app.route(route="hello", methods=["GET", "POST"])
def hello(req: func.HttpRequest) -> func.HttpResponse:
    name = req.params.get("name")
    if name is None and req.method == "POST":
        try:
            body = req.get_json()
        except ValueError:
            body = None
        if isinstance(body, dict):
            name = body.get("name")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80:
        return func.HttpResponse("Provide a name (1 to 80 characters).", status_code=400)
    return func.HttpResponse(f"Hello, {name.strip()}!")
```

The decorator sets the URL path. The host adds `/api` by default. The handler looks for a query parameter and then a JSON field. Query input has precedence. A missing, empty or excessively long name produces a client error.

In VS Code press **Ctrl+Shift+P**, select **Azurite: Start** and keep the emulator running. It supplies local host storage only. The claims functions will contact the actual Azure lake.

In terminal A run the host. Leave it running. Check that the console lists the Hello URL.

```powershell
func start
```

In a second PowerShell terminal, terminal B, test both forms of input.

```powershell
$localBase = 'http://localhost:7071/api'
Invoke-RestMethod "$localBase/hello?name=Asha%20Rao"
Invoke-RestMethod "$localBase/hello" -Method Post -ContentType 'application/json' -Body '{"name":"Ravi"}'
curl.exe -i "$localBase/hello"
```

Expect **Hello, Asha Rao!**, **Hello, Ravi!** and **HTTP 400** for the missing argument. Local Core Tools normally bypasses function keys. Restrict this host to your own machine. Stop terminal A with Ctrl+C before continuing.

## 4. Create the Bronze and Silver containers

Use the [Azure portal](https://portal.azure.com/) with permission to create a resource group, a storage account and a Function App. An authorized role administrator must be able to assign data roles. Storage, compute, logs and networking can incur charges. Use a dedicated practice group and check estimates.

1. Open **Resource groups > Create**. Choose your subscription, a region supporting Flex Consumption and a unique practice group such as `rg-claims-a7`.
2. Open **Storage accounts > Create**. Choose that group and region. Use a globally unique lowercase name, Standard general-purpose v2 and locally redundant storage. Under **Advanced**, enable **Hierarchical namespace**. Keep secure transfer required and anonymous blob access disabled.
3. Use an approved network configuration that permits your computer and the deployed app to reach the lake. Authentication cannot bypass storage firewall rules. Keep private networking policies in place.
4. After creation, open the lake account's **Access control (IAM) > Add > Add role assignment**. Have an authorized operator assign your user **Storage Blob Data Contributor** at this practice account for upload, download and user delegation key generation. You also need management visibility such as Reader. Do not give this account-wide role to the app.
5. Open **Data storage > Containers > + Container**. Create two private containers named exactly `bronze` and `silver`. Use your Microsoft Entra user account for portal data access. The code uses Blob APIs against the HNS-enabled account. ADLS exposes the same files through the Blob and DFS interfaces.

**Create a folder named `sample` and save this as `sample/claims.csv` in UTF-8.** Keep the header unchanged.

**Copy into `sample/claims.csv`**

```csv
claim_id,policy_id,claim_type,status,amount_cents
C001,P101,Auto,Approved,125000
C002,P102,Health,Approved,80000
C003,P103,Auto,Rejected,30000
C004,P104,Health,Pending,45000
C005,P105,Auto,Approved,75000
C006,P106,Health,Approved,20000
C005,P105,Auto,Approved,75000
```

Open **bronze > Upload** and choose the CSV itself. Leave the destination directory blank. Confirm the object name is **claims.csv** at the container root. Leave Silver empty.

## 5. Write and test the pandas transformation

Each row represents a claim snapshot. The last row repeats C005. Keep one copy of identical claims. Reject conflicting snapshots for one claim ID because this input has no revision field. Count all unique claims, count approvals separately and total only approved amounts. Integer cents prevent floating-point rounding.

**Copy into `transform.py`**

```python
from io import BytesIO

import pandas as pd


class InvalidClaims(ValueError):
    pass


def transform(raw: bytes):
    try:
        df = pd.read_csv(BytesIO(raw), dtype="string", keep_default_na=False,
                         encoding="utf-8-sig", skip_blank_lines=False)
    except (ValueError, UnicodeError) as exc:
        raise InvalidClaims("Expected UTF-8 CSV.") from exc

    columns = ["claim_id", "policy_id", "claim_type", "status", "amount_cents"]
    if list(df.columns) != columns or df.empty or not isinstance(df.index, pd.RangeIndex):
        raise InvalidClaims("Check the header, row width and input rows.")
    for col in columns:
        df[col] = df[col].str.strip()
    if df.isna().any().any() or df.eq("").any().any():
        raise InvalidClaims("Missing claim fields.")
    if not df.status.isin(["Approved", "Pending", "Rejected"]).all():
        raise InvalidClaims("Unknown claim status.")
    if not df.amount_cents.str.fullmatch(r"[0-9]{1,10}").all():
        raise InvalidClaims("Expected nonnegative integer cents, up to ten digits.")

    received = len(df)
    df["amount_cents"] = df.amount_cents.astype("int64")
    df = df.drop_duplicates()
    if df.claim_id.duplicated().any():
        raise InvalidClaims("Conflicting versions of a claim ID.")

    df["approved_cents"] = df.amount_cents.where(df.status.eq("Approved"), 0)
    df["approved"] = df.status.eq("Approved").astype("int64")
    summary = (df.groupby("claim_type", as_index=False, sort=True)
               .agg(claim_count=("claim_id", "size"),
                    approved_count=("approved", "sum"),
                    approved_cents=("approved_cents", "sum")))
    output = summary.to_parquet(index=False, engine="pyarrow", compression="snappy")
    return output, {
        "received": received, "unique_claims": len(df),
        "duplicates_removed": received - len(df), "groups": len(summary),
        "approved_cents": int(summary.approved_cents.sum())
    }
```

Test the computation before connecting to storage. In the activated environment in terminal A, run the following commands.

```powershell
python -c "from pathlib import Path; from transform import transform; data,stats=transform(Path('sample/claims.csv').read_bytes()); Path('preview.parquet').write_bytes(data); print(stats)"
python -c "import pandas as pd; print(pd.read_parquet('preview.parquet').to_string(index=False))"
```

| claim_type | claim_count | approved_count | approved_cents |
|---|---:|---:|---:|
| Auto | 3 | 2 | 200000 |
| Health | 3 | 2 | 100000 |

Seven input rows become six distinct claims. Auto approvals contribute 125000 + 75000 cents. Health contributes 80000 + 20000 cents. Four approved claims total **300000 cents**, or 3000.00 currency units. Pending and rejected amounts contribute zero.

This exercise publishes an aggregate to Silver as requested. In a larger design, Silver might retain cleaned claim-level records and Gold might hold the aggregate. The output here contains no policy or claim identifiers.

## 6. Connect the transformation to ADLS

**Copy into `pipeline.py`**

```python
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
```

The function downloads a bounded byte range from a fixed object. It reads one byte beyond the 5 MiB limit to detect oversized samples. PyArrow serializes the result in memory. The writer replaces a fixed output for each authentication method, so repeating a request with unchanged input cannot append duplicate totals. Run the demonstrations sequentially. Concurrent writers targeting the same file would need coordination or versioned paths.

The request body cannot select an arbitrary storage account or path. The pipeline obtains the two credentials from the handler that called it. The function returns a summary, never the tokens or raw records.

## 7. Create scoped SAS tokens

A **shared access signature (SAS)** is a signed permission grant. Anyone possessing the token can exercise its granted permissions until it expires or is revoked. Use two separate grants. The reader needs access to one input. The writer needs to create and replace output in this disposable Silver container.

1. In the portal open the lake account, **Containers > bronze > claims.csv > Generate SAS**. Select **User delegation key**, **Read** only, **HTTPS only** and a short validity covering the exercise. Ensure the start is already valid. Choose **Generate SAS token and URL**.
2. Copy the **Blob SAS token** field only. In private `local.settings.json`, paste it between the quotes for `BRONZE_SAS`. A leading question mark is accepted. Preserve URL encoding. Never paste the full URL.
3. Return to **Containers** and open the **silver** container's **Shared access tokens** or **Generate SAS** action. Choose **User delegation key**, **Create** and **Write**, HTTPS only and a short validity. Create a **container** SAS because the output does not exist yet. Put its token in `SILVER_SAS`. Omit List, Delete and Read.
4. Set `LAKE_ACCOUNT` to the bare storage account name. Save the private file. Keep `AzureWebJobsStorage` pointing at Azurite locally.

If the portal does not offer delegation signing for the container, use these Azure CLI commands instead. Run in the project directory with the same authorized account. This block writes tokens directly to your private settings without displaying them. It replaces the two SAS values. Make sure `local.settings.json` exists and the account name has been filled in first.

```powershell
az login
az account show --query "{name:name,id:id}" -o table
$settings = Get-Content -Raw local.settings.json | ConvertFrom-Json
$lake = $settings.Values.LAKE_ACCOUNT
$expiry = (Get-Date).ToUniversalTime().AddHours(2).ToString("yyyy-MM-ddTHH:mm'Z'")
$readSas = az storage blob generate-sas --account-name $lake --container-name bronze --name claims.csv --permissions r --expiry $expiry --https-only --auth-mode login --as-user -o tsv
if ($LASTEXITCODE -ne 0 -or !$readSas) { throw 'Bronze SAS generation failed' }
$writeSas = az storage container generate-sas --account-name $lake --name silver --permissions cw --expiry $expiry --https-only --auth-mode login --as-user -o tsv
if ($LASTEXITCODE -ne 0 -or !$writeSas) { throw 'Silver SAS generation failed' }
$settings.Values.BRONZE_SAS = $readSas
$settings.Values.SILVER_SAS = $writeSas
[IO.File]::WriteAllText((Resolve-Path local.settings.json).Path, ($settings | ConvertTo-Json -Depth 5))
Remove-Variable readSas,writeSas,settings
```

## 8. Create the SAS function

**Copy into `claims_sas.py`**

```python
import os

import azure.functions as func
from azure.core.credentials import AzureSasCredential

from pipeline import process

bp = func.Blueprint()


def sas_credentials():
    def token(key):
        value = os.environ[key].strip().lstrip("?")
        if not value or "://" in value or "sig=" not in value:
            raise KeyError(key)
        return AzureSasCredential(value)

    return token("BRONZE_SAS"), token("SILVER_SAS")


@bp.function_name(name="ClaimsSas")
@bp.route(route="claims/sas", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def claims_sas(req: func.HttpRequest) -> func.HttpResponse:
    return process("sas", sas_credentials)
```

A blueprint holds functions defined outside `function_app.py`. This handler reads the private settings, wraps each token in an Azure SAS credential and passes both to the shared processor. The application does not require an account key.

## 9. Create the managed identity function

**Copy into `claims_identity.py`**

```python
import azure.functions as func
from azure.identity import ManagedIdentityCredential

from pipeline import process

bp = func.Blueprint()
_identity = ManagedIdentityCredential()


def identity_credentials():
    return _identity, _identity


@bp.function_name(name="ClaimsIdentity")
@bp.route(route="claims/identity", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def claims_identity(req: func.HttpRequest) -> func.HttpResponse:
    return process("identity", identity_credentials)
```

The Functions host supplies an identity endpoint in Azure. The SDK obtains a storage access token using the app's system-assigned identity and refreshes it as needed. This handler never reads either SAS setting. Creating the credential object does not grant permissions. An ordinary local computer lacks the deployed app's identity. Test this endpoint after deployment.

**Append the following lines once at the bottom of `function_app.py`**, below Hello. Leave the existing function in place. Skip this step in the ready-made project.

```python
from claims_sas import bp as sas_bp
from claims_identity import bp as identity_bp

app.register_functions(sas_bp)
app.register_functions(identity_bp)
```

In terminal A start the host again with `func start`. Verify it lists **Hello**, **ClaimsSas** and **ClaimsIdentity**. In terminal B invoke the SAS endpoint. It needs no request body.

```powershell
$localBase = 'http://localhost:7071/api'
Invoke-RestMethod "$localBase/claims/sas" -Method Post
```

Check **Containers > silver > Refresh** for **claims-sas.parquet**. This is a real cloud write from your local machine. Stop the host with Ctrl+C in terminal A.

## 10. Create the Function App in Azure

1. In the portal search **Function App > Create**. Choose **Flex Consumption** in a supported region. Select the practice subscription and resource group. Choose a globally unique name such as `fn-claims-a7xyz`, the Python runtime and Python **3.12**. Use the same region as the lake when supported.
2. For this small pandas example, choose a 2,048 MB instance if offered, with no always-ready instances. Review the pricing and platform options. For host and deployment storage, allow the wizard to create a **separate** standard storage account. Preserve the generated runtime and deployment settings.
3. Configure networking according to your sandbox policy. The app must reach the lake and the client must reach the app. Keep HTTPS required. Application Insights is useful for invocation failures and may incur charges. Review the configuration and create the app.
4. Open the deployed app. Under **Settings > Environment variables > App settings** add `LAKE_ACCOUNT`, `BRONZE_SAS` and `SILVER_SAS` using the private values from section 7. Enter each as an individual value without JSON quotes. Apply and confirm. Use fresh tokens if necessary.
5. Never copy `UseDevelopmentStorage=true` to the cloud. Do not publish all local settings. The wizard configures the cloud host storage. This project uses ordinary remote-build deployment from your computer. The portal's **Code + Test** editor may be read-only for deployed Python apps.

## 11. Deploy and call the first two endpoints

In terminal A, from the project root with the virtual environment active, sign in and select the subscription containing your app. Replace both placeholders.

```powershell
az login
az account set --subscription '<subscription ID>'
$appName = '<your Function App name>'
func azure functionapp publish $appName
```

Core Tools requests a remote build for Python by default. Azure installs the packages listed in `requirements.txt` for its Linux runtime. Keep the local Windows virtual environment excluded. Treat deployment output containing invocation URLs as private. In the portal, refresh the app's **Functions** list and verify all three names.

**Get the URL and a key.** Copy the actual default domain from **Overview**, including any generated suffix. Under **Functions > App keys** locate a host function key such as **default**. Avoid the master key. A host function key works across this demo app. For individual clients prefer narrower function-specific keys or authenticated application access. A function key is a shared secret and does not identify a person.

In terminal B replace the domain and enter the key at the masked prompt. The HTTP header carries the key so it stays out of the request URL.

```powershell
$base = 'https://<actual-default-domain>/api'
$secret = Read-Host 'Paste the host function key' -AsSecureString
$headers = @{ 'x-functions-key' = [Net.NetworkCredential]::new('', $secret).Password }
Invoke-RestMethod "$base/hello?name=Asha" -Headers $headers
Invoke-RestMethod "$base/claims/sas" -Method Post -Headers $headers
```

The second call should replace `silver/claims-sas.parquet` and return this summary.

```json
{
  "mode": "sas",
  "output": "silver/claims-sas.parquet",
  "received": 7,
  "unique_claims": 6,
  "duplicates_removed": 1,
  "groups": 2,
  "approved_cents": 300000
}
```

## 12. Enable managed identity and grant container access

1. On the **Function App** open **Settings > Identity > System assigned**. Switch **Status** to **On**, save and confirm. If already enabled, leave it on. Record the object (principal) ID. Do not disable any identity supporting deployment or host storage.
2. Before granting lake access, run the identity request below. With no previous grants, expect a failed storage read. Check the response body for `bronze read` and upstream 403. If it succeeds, inspect inherited roles and ACLs. The failure alone cannot rule out a network restriction.
3. Open the **lake account**, then **Data storage > Containers > bronze > Access control (IAM) > Add > Add role assignment**. Choose **Storage Blob Data Reader**. Under **Members**, select **Managed identity > Select members**, choose the subscription, **Function App** and your app's name. Verify the identity and confirm **Review + assign**.
4. After permissions propagate, repeat the call. A successful read followed by a **silver write** denial isolates the missing destination permission.
5. Open the **silver** container's IAM page. Assign **Storage Blob Data Contributor** to the same Function App identity. This built-in role also permits reading and deleting blobs in that container. The scope is limited to the practice Silver container. Use a more restrictive role or ACL design where required.
6. Repeat the call after the assignment becomes effective. The same total should appear with mode **identity** and path **silver/claims-identity.parquet**.

Run this command in terminal B at each checkpoint.

```powershell
Invoke-RestMethod "$base/claims/identity" -Method Post -Headers $headers
```

**Prove the identity path is independent.** In the app's environment variables remove only `BRONZE_SAS` and `SILVER_SAS`. Leave `LAKE_ACCOUNT` and all platform settings intact. Apply the change and let the app restart. Repeat the identity call. It should still succeed. Calling the SAS endpoint should now return HTTP 500 with the missing-settings message. Removing settings does not revoke tokens already copied elsewhere.

## 13. Download and compare both Parquet outputs

As the operator, open **silver** in the portal. Download both Parquet files into your project root under their exact names. Replace earlier downloaded copies if needed. Use the operator's Entra access rather than the write-only SAS.

**Copy into `verify.py`**

```python
from pathlib import Path

import pandas as pd

expected = pd.DataFrame({
    "claim_type": ["Auto", "Health"],
    "claim_count": [3, 3],
    "approved_count": [2, 2],
    "approved_cents": [200000, 100000]
})
for mode in ("sas", "identity"):
    path = Path(f"claims-{mode}.parquet")
    actual = pd.read_parquet(path, engine="pyarrow")
    pd.testing.assert_frame_equal(actual, expected, check_dtype=False)
    print(path, "verified")
    print(actual.to_string(index=False))
```

In terminal A run the following. Each file must pass the comparison with the independently calculated table in section 5.

```powershell
python verify.py
```

The supplied project also contains automated offline tests. Run these from the ready-made project root.

```powershell
python -m unittest discover -s tests -v
```

## 14. Diagnose failures and test a rejected batch

| Symptom | Action |
|---|---|
| Local host cannot connect to storage | Start Azurite and check the local development storage value. |
| Functions list is empty | Check the working directory, Python version, dependency installation, import errors and blueprint registration. |
| HTTP 401 before the handler runs | Verify the actual domain and the function or host key. |
| HTTP 500 with missing SAS settings | Check both names and ensure each value contains only the SAS query string. |
| HTTP 502 with upstream 403 | Inspect the reported stage. Check SAS scope, expiry, signing principal permissions, managed identity roles and network rules. |
| HTTP 502 with upstream 404 | Check container names, filename case and whether claims.csv is at the root. |
| HTTP 413 or 422 | Use the small UTF-8 sample and check required fields, unique claim IDs, status spelling and integer cents. |
| Publish fails while installing packages | Confirm Linux remote build, Python 3.12, requirements.txt at the root and the build logs. |

**Negative test.** Keep the original sample. Upload a copy with the same name containing a negative amount, replacing only the practice Bronze object. Invoke the identity endpoint. Expect HTTP 422. Verify the previously published Silver object remains unchanged because validation occurs before upload. Restore the original CSV and invoke again.

**Scaling boundary.** This HTTP example loads the whole sample into memory. For large claim histories, use the function to validate an arrival and enqueue work. Process large partitions in a suitable data engine, publish separate outputs per batch and track processed versions. Do not let an HTTP caller choose arbitrary file paths.

## 15. Clean up

- Clear the header variables in terminal B with `Remove-Variable headers,secret`. Remove local SAS values from private settings. Keep secrets out of version control and shared output.
- Stop the local Functions host and Azurite. Remove any temporary role assignments on retained resources. If keeping the app, remove the demonstration endpoints or maintain proper authentication.
- For a disposable deployment, inspect the resource group contents, including the hosting plan, host storage, lake, monitoring and log resources. Delete the group only if everything belongs to this exercise. Check for associated resources outside the group.

## Microsoft Learn

- [Python programming model and blueprints](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-python) and [Python deployment builds](https://learn.microsoft.com/en-us/azure/azure-functions/python-build-options)
- [Flex Consumption setup](https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-how-to) and [Function App settings](https://learn.microsoft.com/en-us/azure/azure-functions/functions-how-to-use-azure-function-app-settings)
- [Generate SAS tokens](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/authentication/create-sas-tokens?tabs=azure-portal&view=doc-intel-4.0.0) and [upload blobs from Python](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blob-upload-python)
- [Managed identity for Functions](https://learn.microsoft.com/en-us/azure/app-service/overview-managed-identity) and [assign blob data roles](https://learn.microsoft.com/en-us/azure/storage/blobs/assign-azure-role-data-access)
