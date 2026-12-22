# Azure Storage – Hands-on Exercise

## Objective

Practice managing Azure Blob Storage using the Azure Portal (UI), Azure CLI and Python SDK. Complete all tasks independently and verify the results after each operation.

## 1. Prerequisites

- Access to an Azure subscription and permission to create storage resources.
- Azure CLI and Python 3 installed.
- Python packages: `azure-storage-blob` and `azure-identity`.
- Prepare three small sample files: `customers.csv`, `policies.csv` and `claims.csv`. Use synthetic data only.
- Authenticate using your Azure account. Ensure you have the **Storage Blob Data Contributor** role at the appropriate scope for data operations. Management-plane permissions alone may not grant blob access.

## 2. Create a storage account

Create a storage account using the Azure Portal.

| Setting | Requirement |
|---|---|
| Logical naming convention | `temp_username_lake` |
| Actual Azure storage account name | `tempusernamelake` (replace `username` with your own username) |
| Resource group | Use the resource group assigned by your trainer |
| Region | Use the region assigned by your trainer |
| Performance | Standard |
| Redundancy | LRS |
| Account type | General-purpose v2 (StorageV2) |
| Hierarchical namespace | Enabled |
| Anonymous blob access | Disabled |

**Naming rule:** Azure storage account names must be globally unique, contain only lowercase letters and numbers, and be 3–24 characters long. Underscores are not allowed. Shorten your username or append a numeric suffix if necessary.

Enable hierarchical namespace to use real directories through Azure Data Lake Storage Gen2. In this exercise, a container is also called a file system.

Record your storage account name, resource group, region, blob endpoint and Data Lake endpoint.

## 3. Create containers

Create three private containers in the same storage account, using the specified method.

| Container | Method |
|---|---|
| `portal-lab` | Azure Portal |
| `cli-lab` | Azure CLI |
| `python-lab` | Python |

List all containers using each of the three methods and verify that all three exist.

## 4. Create directories

Using the method assigned to each container, create the following directory structure inside **each** container:

```text
<container>/
├── raw/
│   ├── customers/
│   └── policies/
├── processed/
│   └── claims/
└── archive/
```

Create the directories before uploading files. Verify that the empty `archive` directory exists.

## 5. Upload files

Upload the following files to each container using its assigned method.

| Local file | Destination path |
|---|---|
| `customers.csv` | `raw/customers/customers.csv` |
| `policies.csv` | `raw/policies/policies.csv` |
| `claims.csv` | `processed/claims/claims.csv` |

Verify the file names, sizes and destination paths after uploading.

## 6. List directories and files

Perform the following operations using the Azure Portal, Azure CLI and Python, on their respective containers:

- List the root-level directories.
- List the contents of `raw/`.
- List the files inside `raw/customers/`.
- List all directories and files recursively (in the portal, navigate through each directory).
- Identify the empty directory.
- Inspect the properties of `customers.csv`, including its size and last modified time.

## 7. Download files

Using each method, download all three files from its assigned container.

Save the downloaded files into separate local folders: `downloads/portal/`, `downloads/cli/` and `downloads/python/`.

Compare the downloaded files with the originals and verify that their contents match. If using Cloud Shell, download from the shell to your local computer if necessary.

## 8. Delete files

Using each method, delete `raw/customers/customers.csv` from its assigned container.

Verify that the file is no longer listed and that the `raw/customers/` directory still exists.

## 9. Delete directories

Using each method, perform the following in its assigned container:

1. Delete the empty `archive/` directory.
2. Delete the now-empty `raw/customers/` directory.
3. Delete the non-empty `raw/policies/` directory and its contents. Use recursive deletion where required.
4. List the remaining directories and files.
5. Verify that `processed/claims/claims.csv` is unaffected.

## 10. Delete containers

Delete each container using its assigned method:

- `portal-lab` using Azure Portal.
- `cli-lab` using Azure CLI.
- `python-lab` using Python.

List containers again using all three methods and verify that the lab containers are no longer present in the active listing. Soft-delete settings may retain recoverable copies.

## 11. Implementation requirements

### Azure Portal

Use the storage account's container/file system interface to perform all assigned operations. Use Microsoft Entra authentication where available.

### Azure CLI

- Use `az login` if authentication is required.
- Explore the `az storage container`, `az storage blob` and `az storage fs` command groups using `--help`.
- Use `--auth-mode login` for supported storage data commands.
- Use the Data Lake file system commands for directory operations.
- Save your commands in a shell script named `storage_lab.sh`.

### Python

- Install `azure-storage-file-datalake` in addition to the prerequisite packages.
- Use `DefaultAzureCredential` with your authenticated Azure CLI session or another authorized identity.
- Explore `BlobServiceClient`, `ContainerClient`, `BlobClient`, `DataLakeServiceClient`, `FileSystemClient` and `DataLakeDirectoryClient`.
- Use the Data Lake SDK for real directory operations.
- Write your own Python program named `storage_lab.py` or notebook named `storage_lab.ipynb`.
- Do not hardcode account keys, passwords or SAS tokens.
- Display meaningful output after every operation.

## 12. Completion checklist

| Operation | Azure Portal | Azure CLI | Python |
|---|---|---|---|
| Create container | ☐ | ☐ | ☐ |
| List containers | ☐ | ☐ | ☐ |
| Create directories | ☐ | ☐ | ☐ |
| Upload files | ☐ | ☐ | ☐ |
| List directories | ☐ | ☐ | ☐ |
| List files | ☐ | ☐ | ☐ |
| Download files | ☐ | ☐ | ☐ |
| Delete files | ☐ | ☐ | ☐ |
| Delete directories | ☐ | ☐ | ☐ |
| Delete containers | ☐ | ☐ | ☐ |

## 13. Submission

Submit your CLI script, Python program or notebook, screenshots of portal operations, and evidence of successful verification. Include a short explanation of the difference between a storage account, container, directory and blob.

## 14. Cleanup

After collecting evidence, delete your own lab storage account if authorized by your trainer. Do not delete shared resource groups or resources belonging to other students. Azure storage and transactions may incur charges.

## References

- [Azure Blob Storage documentation](https://learn.microsoft.com/en-us/azure/storage/blobs/)
- [Azure Data Lake Storage documentation](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction)
- [Azure CLI storage reference](https://learn.microsoft.com/en-us/cli/azure/storage)
