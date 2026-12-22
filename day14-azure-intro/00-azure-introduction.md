# Introduction to Microsoft Azure

## Use cloud services

Microsoft Azure is a cloud platform. Instead of buying servers, you can request computing power, storage and networking over a network. Microsoft operates the physical infrastructure. You choose which resources to use, who can access them and how much capacity to provision.

Follow a sales report through the cloud. Upload a CSV file to **Azure Blob Storage**, run Python on **Azure Virtual Machines** to clean the rows, and save the results in **Azure SQL Database**. Connect **Power BI** to the database to build a report.

Use the Azure portal, the Azure CLI or a programming library such as the Python SDK to manage resources. Select a subscription for billing and group related resources in a resource group. Check charges for provisioned capacity, stored data, operations and data transfer.

## Choose a service model

Start with the part of the system you want to manage.

![Responsibility chart showing how the provider manages more layers from IaaS through SaaS](assets/service-models.svg)

| Model | What you do | Example |
| --- | --- | --- |
| Infrastructure as a service (IaaS) | Rent a virtual machine. Patch the operating system, install Python and run your code. | Azure Virtual Machines |
| Platform as a service (PaaS) | Use a managed platform. Define tables, write queries and control database access while Microsoft maintains the database engine. | Azure SQL Database |
| Software as a service (SaaS) | Sign in to a complete application. Configure reports and decide who can view them. | Power BI service |

Across all three models, protect your data, manage identities and review permissions. For example, a managed reporting service still relies on you to restrict access to confidential sales figures.

## Locate your resources

A **region** is a geographic area containing datacenters connected by a low-latency network. Choose a region close to users and data sources. Check data residency requirements, pricing and service availability before deploying.

An **availability zone** is a physically separate group of one or more datacenters within a region. Each zone has independent power, cooling and networking. A failure in one zone can leave the others running.

A **datacenter** is a physical facility containing servers, storage devices and network equipment. A single facility can house many independent copies of data, but a facility outage can affect all of them.

![One Azure region with three independent zones, each containing a datacenter and a copy of sales.csv](assets/region-zones.svg)

The diagram shows one datacenter per zone for simplicity. Check whether your region and service support zones. A **zonal** resource runs in a selected zone. A **zone-redundant** service distributes resources across zones. Placing a single virtual machine in one zone leaves it dependent on that zone.

## Choose storage redundancy

Redundancy means keeping additional copies so a failure does not destroy the only copy. Choose an Azure Storage setting based on the failure you need to handle.

| Setting | Copies in the primary region | Copies in a secondary region |
| --- | --- | --- |
| Locally redundant storage (LRS) | Three in one physical location | None |
| Zone-redundant storage (ZRS) | Three across independent zones, as shown above | None |
| Geo-redundant storage (GRS) | Three in one physical location | Three in one physical location |
| Geo-zone-redundant storage (GZRS) | Three across independent zones | Three in one physical location |

Azure writes the primary copies synchronously. For GRS and GZRS, it copies data to the secondary region asynchronously. A regional failover can therefore lose recent writes. Use RA-GRS or RA-GZRS for read access to the secondary endpoint before failover. Writes require an active primary.

For a practice CSV that you can recreate, consider LRS. To keep the CSV accessible through a zone outage, choose ZRS and make sure the application reading it can also survive that outage. For regional recovery, evaluate GRS or GZRS and plan how to switch regions.

**Protect against accidental deletion separately.** Deleting a blob can propagate to its replicas. Enable soft delete, versioning where supported, or a separate backup to recover deleted or overwritten files.

## Practice with Blob Storage

Create a storage account to provide an endpoint for your data. Use a container to group blobs. A blob stores an object such as a CSV file. In a flat namespace, the slash in the blob name `temp/sales.csv` makes it appear inside a directory.

Open [Get started with Azure Blob Storage in Python](01-azure-python-get-started.ipynb) to upload a file, verify the downloaded copy and delete the test blob.

Read more in Microsoft Learn on [availability zones](https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview) and [Azure Storage redundancy](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy).
