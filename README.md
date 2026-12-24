# Network Security MLOps

This project ingests phishing data, splits it into training and test datasets,
validates the data, and transforms it for model training.

## Configure data ingestion

Copy `.env.example` to `.env` and set the values for your environment. Never
commit `.env` or put access tokens in source control.

The bundled dataset is used by default:

```dotenv
DATA_SOURCE=csv
DATASET_PATH=Network_Data/phishingdata.csv
```

For Databricks SQL warehouse ingestion, set `DATA_SOURCE=databricks` and provide
the workspace hostname, HTTP path, access token, and the three-part table name:

```dotenv
DATA_SOURCE=databricks
DATABRICKS_SERVER_HOSTNAME=your-workspace-hostname
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/your-warehouse-id
DATABRICKS_TOKEN=your-access-token
DATABRICKS_CATALOG=your_catalog
DATABRICKS_SCHEMA=your_schema
DATABRICKS_TABLE=your_table
```

The Databricks table must contain the columns described in
`data_schema/schema.yaml`. Alternatively, `DATA_SOURCE=mongodb` uses the
existing MongoDB ingestion with `MONGO_DB_URL`.

Install dependencies and run the pipeline from the repository root:

```powershell
pip install -r requirements.txt
python main.py
```

Pipeline artifacts, including the feature-store CSV and train/test splits, are
written under `Artifacts/<run-timestamp>/`.
