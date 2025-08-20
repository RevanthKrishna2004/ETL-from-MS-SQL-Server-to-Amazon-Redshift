import sys
# Standard Python sys library to handle command-line arguments passed to the job

from awsglue.transforms import *
# Glue-provided transforms (e.g., ApplyMapping, DropFields, Filter) for ETL operations

from awsglue.utils import getResolvedOptions
# Utility function to fetch job parameters that were passed in through the Glue job run

from awsglue.context import GlueContext
# GlueContext extends SparkContext and provides methods to create DynamicFrames

from awsglue.job import Job
# Glue Job class to manage the lifecycle of the ETL job (init, commit, etc.)

from pyspark.context import SparkContext
# SparkContext is the entry point to Spark functionality (used under the hood by Glue)

## Get arguments from Glue job parameters
args = getResolvedOptions(sys.argv, ['JOB_NAME'])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# --- Read from SQL Server using a Glue connection ---
# Replace 'my-sqlserver-connection' with the actual Glue connection name
sqlserver_df = glueContext.create_dynamic_frame.from_options(
    connection_type="sqlserver",
    connection_options={
        "connectionName": "my-sqlserver-connection",   # Glue connection for SQL Server
        "dbtable": "dbo.your_table"                    # Replace with schema.table
    }
)

# --- Example transformation: drop nulls in a column ---
transformed_df = sqlserver_df.drop_null_fields(["important_column"])

# --- Write to Redshift using a Glue connection ---
# Replace 'my-redshift-connection' with the actual Glue connection name
redshift_tmp_dir = "s3://your-temp-bucket/temp/"  # must exist and be writable
glueContext.write_dynamic_frame.from_jdbc_conf(
    frame=transformed_df,
    catalog_connection="my-redshift-connection",   # Glue connection for Redshift
    connection_options={
        "dbtable": "public.your_target_table",     # Target schema.table in Redshift
        "database": "your_redshift_db"             # Redshift database name
    },
    redshift_tmp_dir=redshift_tmp_dir
)

job.commit()
