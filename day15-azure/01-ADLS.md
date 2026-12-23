# Azure Data Lake Storage for big data analytics

A retailer wants to know which stores in the South region generated the most net sales. Its checkout systems record individual purchases, its website emits JSON events and its finance system exports returns as CSV files. A simple report depends on resolving duplicates, matching returns to purchases and reading the right subset of a large collection of files.

**Azure Data Lake Storage (ADLS Gen2)** is a set of capabilities built into Azure Blob Storage. It gives analytics applications a hierarchical file system over Azure object storage. In this example, ADLS preserves the source files and stores the cleaned results. Apache Spark processes the records. A SQL engine calculates totals that a reporting tool can display.

![Orders flow through ingestion, raw ADLS files, Spark and curated ADLS files to a SQL report. Identity and governance span the pipeline.](assets/adls-architecture.svg)

## 1. What makes a collection of files a data lake?

A **data lake** is a shared repository that keeps data in multiple forms, from original source records to datasets prepared for analysis. A single purchase can appear in several forms because each serves a different purpose.

| Form | Retail example | Why keep it? |
|---|---|---|
| Structured | Order lines with a fixed set of typed fields | Calculate quantities and revenue |
| Semi-structured | JSON event with optional promotion details | Preserve fields that vary by source |
| Unstructured | Scanned return receipt | Support document analysis and dispute review |

A lake can accept a file before anyone has defined a relational table for it. **Schema on read** means the reader supplies or discovers the structure when interpreting the data. Two readers could interpret the value `00127` differently. Converting it to a number loses the leading zeros of a store code. A curated dataset resolves that ambiguity by enforcing a shared definition when writing the cleaned records.

The value of keeping original records becomes clear when a rule changes. If a promotion was incorrectly deducted twice, engineers can recompute sales from the source events. A stored regional total alone cannot reveal which purchases were affected.

## 2. Start with Azure Blob Storage

A **blob** is a binary large object. Object storage identifies a sequence of bytes by a name and associates properties and metadata with it. A CSV, a compressed Parquet file and a photograph can all be blobs. Their internal meaning comes from the application reading them.

| Azure concept | Example | Responsibility |
|---|---|---|
| Storage account | `retailstore01` | Provides the service endpoints and settings for networking, redundancy and namespace |
| Container | `curated` | Groups objects and provides a scope for data access |
| Directory with HNS enabled | `sales/region=South/` | Organizes related files and supports path permissions |
| File or blob | `part-001.parquet` | Holds the actual bytes |
| Record inside the file | A purchase at store 127 | Interpreted by a reader that understands the file format |

### Why the blob type matters

**Block blobs** organize content into blocks that can be uploaded separately and committed into an object. These are the usual choice for data lake files. **Append blobs** specialize in adding content at the end, such as log entries. **Page blobs** support updates to specific byte ranges and are associated with virtual disk workloads. These are Blob Storage concepts. Account and protocol support varies by type.

A block blob and a Parquet file describe different layers of the same object. Azure manages the blob. Parquet specifies how a reader finds columns and groups of rows inside its bytes. An Azure block boundary need not match a Parquet row group.

[Microsoft Learn on Blob Storage and blob types](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-introduction)

## 3. What the hierarchical namespace changes

A **namespace** is the system that maps names to stored objects. A slash in a path can look identical in two accounts while the storage service treats it differently.

![Flat storage holds three complete keys. In a hierarchical namespace, sales contains east and west directories with their own files.](assets/adls-namespace.svg)

In a **flat namespace**, the object name includes the complete string `sales/east/a.parquet`. A client can list names beginning with `sales/east/` and display a folder. That shared prefix is a naming convention. Renaming the apparent folder generally requires finding the matching blobs, copying them to new names and deleting the originals.

With a **hierarchical namespace (HNS)**, the service stores directory entries. The directory `east` can exist even when empty. It can have an owner and access permissions. An application can rename the directory within the same file system through one atomic namespace operation.

### Why an atomic rename matters to Spark

Imagine a distributed job writing 10,000 output files. Each worker finishes independently. A reader that lists the destination while workers are writing could see an incomplete result.

A writer using a directory-based commit can put its outputs in a staging directory, verify successful completion and rename that directory to a previously unused published path. With HNS, readers looking for that destination see it appear as a unit. The service can change the directory entry without copying every file to a new name.

**Atomicity has a boundary.** A single rename does not make a sequence of changes across several tables transactional. A move between storage accounts requires data transfer. Publication behavior also depends on the writer's commit protocol.

| Decision | Implication |
|---|---|
| Workload relies on directory operations or path-level permissions | HNS provides native support for those operations |
| Application retrieves independent images by exact object name | A flat namespace may already meet the requirement |
| Existing account has integrations or protection policies | Check feature compatibility before enabling HNS. The change is irreversible. |

[Microsoft Learn on hierarchical namespaces](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-namespace)

## 4. How different applications reach the same data

The Blob and Data Lake interfaces can address the same stored bytes. In Data Lake terminology, a **file system** corresponds to a blob container. The following addresses describe one file in public Azure.

```text
Blob endpoint
https://retailstore01.blob.core.windows.net/curated/sales/region=South/part-001.parquet

Data Lake endpoint
https://retailstore01.dfs.core.windows.net/curated/sales/region=South/part-001.parquet

Hadoop-compatible path
abfss://curated@retailstore01.dfs.core.windows.net/sales/region=South/part-001.parquet
```

The Blob interface supports object operations. The DFS interface exposes file system operations such as directory renames and ACL management. The **Azure Blob File System (ABFS)** driver translates Hadoop file system requests into Azure Storage calls. The `abfss` scheme specifies a secure connection. In that address, the container appears before the `@` symbol.

An ingestion application can land a file through a supported Blob API and a Spark job can read it through ABFS without an extra copy. Both clients still need suitable authorization and network connectivity. Some operations involve both endpoints, which matters when designing private network access.

[Multi-protocol access](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-multi-protocol-access) and [the ABFS driver](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-abfs-driver)

## 5. Follow an order through the analytics architecture

A **pipeline** is a coordinated sequence of data movements and transformations. A common design separates the data by how much processing and validation it has received. The terms Bronze, Silver and Gold describe a design convention. Azure does not automatically create these layers.

| Layer | Example contents | What the pipeline guarantees |
|---|---|---|
| Raw or Bronze | Checkout JSON, return CSV and source identifiers | Original evidence retained under a defined retention policy |
| Validated or Silver | Typed order lines with duplicates removed and returns matched | Consistent identifiers, currency and record definitions |
| Serving or Gold | Net sales grouped by region and store | A documented metric at a level useful for reporting |

**Ingestion.** An orchestrator such as Azure Data Factory can coordinate file copies and transformation jobs. An event stream can arrive through Azure Event Hubs Capture. Source identifiers and batch identifiers make it possible to trace an output back to its input.

**Validation.** Suppose order A17 for ₹1,000 arrives twice because a sender retried delivery. The source also records a ₹200 return. A pipeline identifies the duplicate using a stable event identifier, validates the currency and matches the return to the correct order line. Records with missing identifiers go to a restricted area for investigation.

**Serving.** The correct contribution to net sales is ₹800. Simply summing the two purchases and subtracting the return would report ₹1,800. The reporting table contains a single agreed metric. Its **grain** is what one row represents, such as one store per reporting period. A store total cannot answer which products were returned, so the validated order lines remain useful.

**Replay.** An idempotent pipeline produces the same logical result when given the same inputs again. Stable keys, a record of processed inputs and controlled replacement of affected results prevent retries from inflating totals. ADLS holds the files. The pipeline implements these rules.

## 6. How a large analytical query reads less data

An order lookup asks for a specific transaction. An analytical query might summarize billions of order lines using just a few fields. For the sales report, the engine needs the South region, the store identifier and the net amount. File layout can eliminate much of the work before aggregation begins.

![Four regional partitions with only the store and net columns selected inside the South partition.](assets/adls-pruning.svg)

### Partition pruning

A **partition** groups records by a value that appears in common filters. A path such as `sales/region=South/` encodes a partition value. If the engine recognizes that convention or reads an equivalent catalog definition, it can skip North, East and West when the query specifies South.

The directory structure alone cannot guarantee pruning. A query that filters on an unrelated field, or a reader that does not understand the partition information, may scan every region. A flat namespace can also support partition pruning through prefixes. HNS contributes directory semantics.

### Column projection and row group skipping

A CSV stores the fields of each record together. Finding a column typically requires scanning the text and parsing delimiters. JSON supports nested and optional fields, which helps with ingestion but adds parsing work.

**Apache Parquet** divides data into row groups. Within a row group, values from each column are stored together in column chunks. The file footer records where to find those chunks. A compatible reader can request the ranges for `store` and `net` and skip the other column data. This is **column projection**.

Statistics can narrow the read further. Suppose a row group's store identifiers range from 100 to 199. A filter for store 350 can rule out that entire group. A range of 100 to 500 cannot prove that 350 is present. It only means the reader must investigate. This optimization depends on available statistics and engine support.

### Estimate the effect on a scan

Assume 12 TB of compressed Parquet data equally distributed across four regions. Suppose the selected columns account for 20% of the stored column bytes.

| Stage | Calculation | Illustrative data volume |
|---|---|---|
| All regions and columns | Full dataset | 12 TB |
| South partition | 12 TB ÷ 4 | 3 TB |
| Store and net columns | 3 TB × 0.20 | 0.6 TB |

Under those assumptions, the selected column data represents 5% of the original volume. The engine also reads metadata and may fetch extra ranges. Uneven regions, compression, caching and query plans affect actual reads. This estimate does not predict the bill or guarantee a proportional speedup.

### Parallel reads and aggregation

The query planner divides the remaining files or ranges among workers. Each worker can calculate partial totals by store. The engine redistributes partial results so that values for the same store meet on the same worker. This network exchange is called a **shuffle**. The final aggregation combines the partial totals.

If one region dominates the dataset, workers may receive very unequal amounts of work. This is **data skew**. Increasing the worker count alone may leave a large task on the critical path. The storage account's throughput, request limits and network path also place bounds on parallel reads.

## 7. Why file size and partition design matter

Consider two ways to store 1 TiB of data. At 1 MiB per file the lake holds 1,048,576 files. At 256 MiB per file it holds 4,096 files. The amount of data is identical. The first layout has 256 times as many file entries to discover and potentially open.

Every file can add listing, authorization, metadata, scheduling and read requests. **Compaction** rewrites small files into fewer larger files while preserving their logical records. It costs compute and write operations, so its value depends on how often readers benefit.

| Layout choice | Likely consequence | Design response |
|---|---|---|
| One partition per order ID | Huge directory count and tiny files | Use a commonly filtered field with fewer distinct values |
| One large unsplittable compressed text file | Few workers can share the read | Use a splittable format with independent read units |
| Many small event batches | Planning and file opening dominate | Keep raw arrivals and compact the analytical copy |
| One partition contains most records | Uneven work across readers | Revisit the partition key and distribution inside large partitions |

The 256 MiB figure illustrates a trade-off. A suitable file size depends on the query engine, compression, available parallelism and typical filters. [Microsoft Learn describes file layout and performance considerations for ADLS](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-best-practices).

## 8. From files to tables and a lakehouse

A directory of Parquet files gives a reader column types and values. It leaves a separate question open. Which files belong to the current version of a table if a writer is replacing old records?

A **table format** such as Delta Lake adds metadata and a transaction log. A compatible reader uses a committed snapshot to determine the active files. A writer correcting order A17 can publish a new version while a reader continues to use the previous snapshot. A tool that blindly scans every Parquet file may count both obsolete and replacement records.

| Component | Question it answers |
|---|---|
| ADLS | Where are the files and who can access the paths? |
| Parquet | How are typed values encoded inside a file? |
| Delta Lake | Which files form a committed version of the table? |
| Catalog | What is the table called, what does it mean and where is it registered? |
| Spark or SQL engine | How should the data be read, joined and aggregated? |

A **lakehouse** combines lake storage with table management, governance and analytical engines. A **data warehouse** presents managed relational tables and SQL-oriented serving capabilities. A retailer can use both, retaining detailed events in the lake and loading selected metrics into a warehouse for reporting.

Storage and compute can scale separately. A transformation cluster can stop while the lake retains the files. A separate SQL engine can read compatible datasets without rebuilding the entire processing environment.

## 9. How storage access tiers affect analytics

An **access tier** changes the economics and availability of stored block blobs. It describes expected usage. Bronze, Silver and Gold describe data preparation. Raw files used repeatedly for model training can belong in Hot storage, while a rarely consulted historical report may fit Cold.

![Hot, Cool and Cold are online. Archive requires rehydration. Capacity costs generally decline and retrieval costs rise toward Archive.](assets/adls-tiers.svg)

| Tier | Read behavior | Example | Main trade-off |
|---|---|---|---|
| Hot | Online, immediate access | Repeated dashboard queries and active transformations | Higher capacity price with lower access costs |
| Cool | Online, immediate access | Source extracts consulted occasionally | Lower capacity price with higher read costs |
| Cold | Online, immediate access | Rarely requested history that must remain queryable | Further capacity savings with more expensive retrieval |
| Archive | Offline, requires rehydration | Retained evidence outside active query paths | Low capacity price with restoration delay and retrieval charges |

**Rehydration** makes archived content readable by bringing it into an online tier or copying it into an eligible online destination. A query that encounters an archived file can fail even if its identity has permission. A directory listing can still show that the object exists.

For standard general-purpose v2 accounts, the account default can supply an inferred online tier for eligible blobs. An explicit blob tier takes precedence. Archive is selected at the blob level and has account and redundancy restrictions. Premium block blob accounts use a separate pricing model. Where supported, **Smart tier** automates movement among Hot, Cool and Cold based on usage.

### Cost depends on the read pattern

Capacity is one part of the total. Other charges can include requests, retrieval, moving data between tiers, network transfer and the compute used to process it. Cool, Cold and Archive can incur early deletion charges if data is deleted, overwritten or moved before the applicable minimum retention period. The exact rules depend on account type and tier.

Consider a 3 TB dataset scanned in full 20 times. Those queries can retrieve 60 TB even though the stored footprint is only 3 TB. A lower capacity rate can be outweighed by retrieval charges. Partition pruning and column projection can reduce that exposure.

**Lifecycle management** uses rules to move or delete eligible blobs. A policy might keep the active sales table online and archive closed source extracts under a separate prefix. The storage policy cannot infer whether a transaction log still references an old data file. Archiving or deleting active table files independently can break current queries or historical snapshots. Table-aware maintenance and storage policies need to agree.

[Microsoft Learn on access tiers, eligibility and billing](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview)

## 10. Secure and govern the lake

A useful design begins with the identity that actually requests the data. For a scheduled pipeline this could be a managed identity. For a shared SQL service it might be a service identity or the signed-in user, depending on configuration. That distinction determines which principal needs storage access.

**Azure RBAC** grants data roles at scopes such as a storage account or container. **Access control lists (ACLs)** provide finer permissions on directories and files in HNS-enabled accounts. For a standard Microsoft Entra request, a sufficient Azure role grant authorizes the operation without needing an ACL grant. An ACL cannot take away access already granted by that role.

Suppose a regional analyst should see only `curated/sales/region=South/`. A Storage Blob Data Reader grant on the whole curated container would also expose the other regions. A path-based design avoids that broad grant and uses a security group with the required ACL entries.

| Operation through ACLs | Required permissions |
|---|---|
| Reach a known file | Execute on the file system root and each directory along the path |
| Read that file | Read on the file in addition to traversal |
| List the South directory | Read and execute on that directory plus traversal of ancestors |
| Create a file | Write and execute on the parent directory plus traversal of ancestors |

An **access ACL** controls the existing item. A **default ACL** on a directory supplies inherited entries for newly created children. Changing the default leaves existing children unchanged. A new file that appears in the correct directory can therefore have different effective access from an older file.

Storage path permissions protect whole files. If a single file contains every region, enforcing regional access requires a suitable query-layer policy or separately protected outputs. Direct access to the underlying file must also respect the intended boundary.

[Azure Data Lake access control model](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control-model) and [ACL semantics](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control)

### Reliability and trust

Redundancy protects against infrastructure failures by maintaining copies. A valid deletion or an incorrect transformation can still affect the dataset. Recovery requires separate safeguards such as supported soft delete features, protected source copies and tested replay procedures.

A catalog records ownership and definitions. **Lineage** links the reported ₹800 back to the purchase and return. Quality checks compare source counts, duplicate counts, rejected records and totals. Together these explain why a reader should trust the number.

## 11. Connect the design decisions

| Observation | Most relevant concept |
|---|---|
| Publishing a directory requires copying thousands of objects | Namespace and commit protocol |
| A regional report reads every region | Partition recognition and filter placement |
| Planning dominates even a small query | File count and compaction |
| A corrected order appears twice | Retry handling or table snapshot selection |
| An authorized reader can list a file but cannot query its archived contents | Storage tier and rehydration |
| A regional analyst can read every region despite restrictive ACLs | Broader Azure data role assignments |

The retailer's report depends on several independent decisions. HNS lets writers publish directories efficiently. Partitioning and Parquet reduce the data a reader needs. The query engine distributes the remaining work. A table format identifies a consistent set of files. Access controls determine who can read them, and storage tiers determine whether those files are available for the intended workload.
