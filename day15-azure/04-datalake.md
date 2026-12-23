# Data lake design from the ground up

A delivery company reports that 95% of parcels arrived as promised. A customer disputes the result. The carrier sent some scans twice, several parcels are still in transit and one depot uploaded its records after the report was published. Can the company explain its number and calculate it again?

A **data lake** is a shared repository that keeps original data alongside datasets prepared for analysis. Its value in this case is the ability to trace a percentage back to individual deliveries, correct the calculation and reuse the same records for other questions.

This guide builds the design from a single scan. The [ADLS guide](01-ADLS.md) explains the Azure storage mechanics behind it.

## 1. Start with the smallest useful fact

A scanner records an **event**, a statement that something happened. The following simplified record says a carrier marked parcel P7 as delivered.

```json
{
  "carrier": "north",
  "event_id": "E31",
  "parcel_id": "P7",
  "event_type": "delivered",
  "occurred_at": "2026-04-08T14:20:00Z"
}
```

Each field earns its place. The carrier identifies the source. The event ID distinguishes this scan from another scan of the same parcel. The parcel ID connects it to an order. The event type distinguishes delivery from pickup. The timestamp records when the scan occurred. The trailing Z indicates UTC.

The event alone cannot answer whether delivery was late. That requires a second fact, the promise made to the customer. The order system owns that promise. **Integration begins when two sources describe different aspects of the same business object.**

![Read from the bottom up. A record belongs to a file, a dataset organizes files, a table defines rows and a metric summarizes those rows.](assets/lake-levels.svg)

| Level | What it adds | Example |
|---|---|---|
| Record | One observation | E31 records delivery of P7 |
| File | A unit of storage and transfer | A JSON Lines file holds one event per line |
| Dataset | A related collection with a purpose, schema and owner | All carrier scans, across many files |
| Table | Named columns, types and a definition of what each row means | One outcome per parcel |
| Metric | An agreed rule for combining rows | Percentage of eligible deliveries that met their promise |

These levels describe different responsibilities. A table can reference files already in a dataset. A metric can be computed by a query without creating another physical copy.

## 2. Why introduce a lake?

A small operator could answer the original question with a spreadsheet containing one row per parcel. The difficulty grows when each team needs a different version of history.

- **Operations** needs the latest status of parcels that have missed their promise.
- **Finance** needs the delivery evidence and claim amounts used to settle disputes.
- **Data science** needs the sequence of scans available *before* a delay occurred.
- **Customer support** needs a restricted view of an individual case.

If every team separately exports the current status, each must interpret carrier codes, remove duplicates and recover missing history. A source system that overwrites the previous status may no longer contain the sequence needed for analysis.

![Order promises, carrier scans and claims feed a common lake. Operations, finance and data science consume different outputs.](assets/lake-reuse.svg)

The lake preserves source evidence within retention limits and gives teams reusable, validated records. A correction to the carrier-code mapping can flow through every dependent output. Teams can still publish different answers because they ask different questions.

**When a simpler design wins.** If a single database already contains the needed history, reports are modest and permissions are straightforward, a reporting view or read replica may be sufficient. A lake introduces pipelines, storage policies, ownership and monitoring. Those costs become worthwhile when historical reconstruction, data variety, scale or reuse matters.

## 3. Work backward from a precise question

Before choosing a storage service, define the result. For this example, the metric is **the percentage of delivered parcels that met their original promise**, among parcels with a valid promise and a confirmed delivery. A parcel delivered exactly at the promised instant qualifies.

| Parcel | Original promise in UTC | Confirmed delivery in UTC | Classification |
|---|---|---|---|
| P7 | Apr 8, 15:00 | Apr 8, 14:20 | On promise |
| P8 | Apr 8, 15:00 | Apr 8, 15:40 | Late |
| P9 | Apr 8, 16:00 | Missing | Open, excluded from this metric |
| P10 | Missing | Apr 8, 14:30 | Missing promise, reported separately |

**Result = 1 qualifying delivery ÷ 2 eligible deliveries × 100 = 50%.** Publish the eligible count, open count and missing-promise count alongside the percentage. If there are no eligible deliveries, display “no eligible deliveries” instead of a misleading zero.

A different question asks what fraction of all promises due by the reporting cutoff were met. If the cutoff is after 16:00 and P9 is still open, that result is **1 ÷ 3 = 33.3%**. Both calculations are meaningful. Their denominators describe different populations.

### Decide the grain before joining

**Grain** describes what one row represents. The order system might contain a single order split into three parcels. Each parcel might generate eight scans and two support claims. Joining every scan directly to every claim for a parcel would produce 8 × 2 = 16 rows. Each claim amount would appear eight times.

A safer design builds a delivery outcome per parcel, aggregates claims per parcel and then joins these two results on the parcel key. The detailed scan and claim tables remain available for investigations. If parcel IDs are unique only within a carrier, both tables need the same composite key.

## 4. Design the first useful architecture

A small batch architecture can support the metric with five components.

```text
Order exports + carrier files
             │
             ▼
      Raw object storage
             │
             ▼                      │
      Validation and matching ──► Rejected records and reasons
             │
             ▼
      Parcel outcomes ──────────► SQL view ──────────► Report
```

**Storage** retains source files and published datasets. **Compute** parses the files, joins records and calculates outcomes. **Orchestration** coordinates dependencies, retries and publication. **Metadata** explains each dataset's structure and origin. **Serving** presents a stable interface to the report.

For example, an orchestrator can wait for the expected order export and carrier manifest before launching a transformation. A manifest is a list of expected inputs, often including file names, sizes or checksums. If a file is missing, the pipeline can mark the report incomplete and keep the previous verified result visible.

Storage and compute can grow independently. A transformation cluster can shut down while files remain available. A SQL engine can read a compatible published table without taking over the transformation job.

## 5. Add streaming when the business needs it

An export is sufficient for a retrospective carrier scorecard. A dispatcher who wants to intervene while a parcel is still moving needs fresher events. The architecture can add a second ingestion path while preserving one set of business definitions.

![Batch copies and buffered scan events enter raw storage. Follow the lower arrows from right to left through validation, serving tables and consumers.](assets/lake-flow.svg)

| Ingestion pattern | What arrives | What the pipeline must remember | Example failure |
|---|---|---|---|
| Full snapshot | Complete source state at a cutoff | Snapshot identifier and completeness | Combining snapshots as if every row were new |
| Incremental extract | Rows changed since a saved position | Last successfully published position and a tie-breaker | Several edits share a timestamp and one is skipped |
| Change data capture (CDC) | Ordered inserts, updates and deletes from a source change log | Source sequence position and operation type | Ignoring deletes leaves obsolete records |
| Event stream | Individual messages, often split across partitions | Processed position in each partition | A retry delivers the same event twice |

A **checkpoint** records how far processing has safely progressed. Saving it before output succeeds can lose data. Saving it after a write can cause a retry to repeat that write if the job fails in between. A robust design coordinates progress with output commits or makes repeated writes safe.

An event broker buffers incoming messages. A consumer persists the events to the lake, and a stream processor can update a low-latency operational view. The historical lake allows reconciliation when delayed data arrives. Both paths should share the rule that defines a completed delivery.

[Azure Architecture Center describes the components of big data architectures](https://learn.microsoft.com/en-us/azure/architecture/data-guide/big-data).

## 6. Make retries safe and corrections explainable

![Three incoming records include a repeated E31. Deduplication on carrier and event ID preserves two unique delivery events.](assets/lake-retry.svg)

Suppose E31 arrives twice and E32 arrives once. E31 is P7's on-promise delivery and E32 is P8's late delivery. Counting incoming messages would give 2 ÷ 3 = **66.7%**. Removing the retry and counting parcel outcomes restores **50%**.

Three separate rules protect the result.

1. **Identify duplicates.** The source guarantees a stable event ID within each carrier. Keep both arrivals in restricted raw storage for diagnosis. In the validated event table, retain one logical event per carrier and event ID.
2. **Handle conflicting versions.** If E31 arrives with a different delivery timestamp, compare source versions or correction indicators. Without a reliable ordering rule, flag the conflict for review. Silently choosing whichever copy arrived last can replace a valid correction with an old retry.
3. **Make publication idempotent.** Reprocessing an input should leave the same logical result. A writer can merge on stable keys or rebuild and replace the affected output partition under a controlled commit.

### Late arrivals and replay

A parcel can be scanned before its promise but uploaded after the report cutoff. The **event timestamp** determines whether delivery met the promise. The **ingestion timestamp** determines when the platform learned about it.

Suppose P9 later supplies a valid delivery scan for 15:50. The corrected delivered-parcel result becomes **2 ÷ 3 = 66.7%**. This happens to match the earlier incorrect percentage caused by a retry. The underlying evidence differs. A trustworthy report carries its input version, eligible count and publication cutoff.

A **replay** reads retained input again. A **backfill** populates or repairs a selected range of historical results. To reproduce a published number, the team also needs the transformation version, business rules and reference data used for that publication. Raw files alone cannot recreate a rule that has been overwritten.

## 7. Organize data by responsibility

The medallion pattern gives readers a way to distinguish source evidence, validated facts and business outputs. These layers are logical agreements. Separate containers, directories, schemas or tables can implement them according to the required security boundary.

| Layer | Grain and example | Acceptance rule |
|---|---|---|
| Bronze or raw | One received message or original file | Source, arrival information and batch ID preserved |
| Silver or validated | One unique scan, one parcel promise or one claim per respective table | Types, keys and source versions checked |
| Gold or serving | One carrier and reporting period per scorecard row | Numerator, denominator and exclusions reconcile |
| Quarantine | One rejected record with reason and source pointer | Restricted access and an assigned owner for resolution |

A possible physical layout follows. File extensions describe encoding. Directory names communicate purpose. The curated table directory may contain multiple files managed by a table writer.

```text
delivery-lake/
├── raw/
│   ├── orders/batch=42/orders.csv
│   └── scans/carrier=north/batch=17/scans.jsonl
├── validated/
│   ├── parcel_promises/
│   ├── scan_events/
│   └── claims/
├── serving/
│   ├── parcel_outcomes/
│   └── carrier_scorecard/
└── quarantine/
    └── scans/reason=missing_event_id/
```

Quarantine needs an exit path. A data steward can obtain the missing ID from the carrier, record the correction and replay the affected records. Monitor rejected counts alongside accepted counts so that silently losing a carrier's data cannot make its score improve.

[Microsoft Learn describes the medallion pattern and its quality layers](https://learn.microsoft.com/en-us/azure/databricks/lakehouse/medallion).

## 8. Choose the physical layout for the workload

**File format** determines how bytes become records. CSV is easy to exchange but needs agreed types and escaping rules. JSON Lines preserves nested event fields and separates records by line. Parquet stores columns in groups so that a reader calculating a metric can fetch a few columns without decoding large payloads such as signature information.

**Partitioning** groups records into separately discoverable subsets. A carrier scorecard frequently filters by reporting period, so grouping outcomes by reporting period can reduce scans. Creating a directory per parcel would create many tiny groups and offer little benefit to a query spanning all parcels.

**Compaction** combines small outputs into larger files to reduce file discovery and scheduling work. Oversized files with few independent read units can limit parallelism. The useful balance depends on the engine and query pattern.

**Table metadata** identifies the files that make up a consistent table version. A table format such as Delta Lake can publish a corrected snapshot while readers continue to use a prior committed snapshot. Reading every file directly can include obsolete versions. Maintenance and retention must respect the table's metadata.

### How a distributed engine calculates the percentage

Workers read different sets of eligible parcel outcomes. Each returns two numbers, the count that met the promise and the eligible count. The coordinator sums each count before dividing.

| Worker | On promise | Eligible | Local result |
|---|---:|---:|---:|
| A | 9 | 10 | 90% |
| B | 1 | 2 | 50% |
| Combined | 10 | 12 | 83.3% |

Averaging the two percentages gives 70%, which weights the two workers equally despite their different populations. Publishing counts with the metric makes later aggregation across regions reliable.

## 9. Define contracts and protect access

A **data contract** records what a producer promises to consumers. For carrier scans, the contract might specify a nonempty string event ID, a carrier identifier, a parcel key, allowed event types, UTC timestamps, a revision rule and an owner responsible for corrections.

Adding an optional depot field may be compatible with existing readers. Changing a parcel identifier from text to an integer can remove leading zeros and break joins. An incompatible change needs a versioned transition and consumer validation.

| Control | Question it answers | Delivery example |
|---|---|---|
| Catalog | Where can someone find the trusted dataset? | Search for carrier scorecard and see its owner and definition |
| Lineage | Which inputs produced a result? | Trace P7's outcome to E31 and the original promise |
| Authorization | Which principal may perform each operation? | A pipeline reads raw scans while analysts read published aggregates |
| Data minimization | Which fields does this consumer need? | Omit names, addresses and signatures from the scorecard |
| Retention | What should remain available for replay? | Retain approved evidence and remove expired sensitive material from derived copies |
| Recovery | Can a bad publication be undone? | Restore a verified snapshot or rebuild from retained inputs |

A **data swamp** develops when files accumulate without ownership, meaning or reliable discovery. A practical publication rule is that each shared dataset has an owner, a documented grain, a schema, a quality status and a visible last successful publication.

## 10. Map the design to Azure

The architecture below is one possible implementation. A small project can use only the batch path and a single processing engine.

| Responsibility | Example Azure component | Role in the delivery example |
|---|---|---|
| Copy and orchestrate | Azure Data Factory | Coordinate source extracts and dependent jobs |
| Buffer events | Azure Event Hubs | Receive carrier scans and allow independent consumers |
| Persist files | Azure Data Lake Storage Gen2 | Store raw evidence and curated table files |
| Process data | Apache Spark on Azure Databricks | Validate scans, resolve retries and build parcel outcomes |
| Serve queries | Databricks SQL | Expose the approved table through SQL |
| Report | Power BI | Show percentages, counts and exceptions |
| Authenticate workloads | Microsoft Entra managed identities where supported | Give each workload access to required resources |
| Discover and govern | Microsoft Purview | Catalog supported sources and capture available lineage |

A pipeline identity needs input reads and controlled output writes. An analyst may need only the SQL view. Direct permission to read sensitive source files could defeat protections applied in a view. The [managed identity notebook](03-managed-identity.ipynb) demonstrates how directory permissions affect a workload.

## 11. Choose between a lake, warehouse and lakehouse

| Design | Strong fit | Responsibility to plan for |
|---|---|---|
| Operational database | Creating orders and updating individual parcel states | Protect transaction performance from large analytical scans |
| Data warehouse | Governed relational reporting with stable business definitions | Model and load the required facts and dimensions |
| Data lake | Preserving diverse evidence for exploration, replay and multiple engines | Define ownership, layout, access and reliable publication |
| Lakehouse | Shared file-based tables requiring controlled updates and consistent snapshots | Coordinate compatible readers, writers, catalog and table maintenance |

These designs can coexist. The operational database owns the order, the lake preserves scans and extracts, and a warehouse can serve a company's established financial model. A lakehouse is useful when teams want managed table behavior over shared lake storage.

[Azure Architecture Center explains data lakes](https://learn.microsoft.com/en-us/azure/architecture/data-guide/scenarios/data-lake) and [compares analytical data stores](https://learn.microsoft.com/en-us/azure/architecture/data-guide/technology-choices/analytical-data-stores).

## 12. Judge whether the design works

A useful lake makes failures visible and recoverable. For the delivery company, the following checks connect technical behavior to the original business question.

| Failure | Evidence to monitor | Recovery |
|---|---|---|
| A carrier sends nothing | Expected source missing from the manifest | Flag incomplete coverage and request the missing extract |
| A retry duplicates a batch | Arrivals rise while unique event count stays flat | Reconcile event keys and replay safely |
| A promise cannot be matched | Unmatched parcel count increases | Inspect key formats and source completeness |
| A transformation publishes bad totals | Outcome counts disagree with the scorecard | Restore the last verified output and rebuild affected results |
| A dashboard becomes expensive | Bytes scanned, files opened and compute usage increase | Review partition filters, compaction and precomputed aggregates |

The original 95% claim becomes defensible when the team can identify the eligible parcels, show the promise and delivery evidence for each one, explain exclusions and reproduce the published calculation. That is the practical value of designing the lake from the record upward.
