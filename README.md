**ETL from MS SQL Server to Amazon Redshift**

**Problem definition:**
This project demonstrates how to migrate data from an on-premises Microsoft SQL Server database into Amazon Redshift using two different AWS services. First, we use **AWS Glue** to build an ETL pipeline that extracts data from SQL Server, applies optional transformations, and loads it into Redshift. Then, we use **AWS Database Migration Service (DMS)** to perform the same migration, highlighting how DMS enables direct database-to-database replication with minimal transformation. 

**Part 1: Using AWS Glue**

**Step 1: Set Up Prerequisites**

1.  Ensure you have an **Amazon Redshift cluster** up and running (make
    note of endpoint, database name, port, user, and password)

2.  Have access to your **SQL Server instance** (hostname, port,
    database name, credentials)

3.  Confirm both are accessible from the same **VPC and subnet**, with
    correct **security groups**

4.  Create an **S3 bucket** for temporary staging data (e g ,
    my-etl-staging-bucket)

**Step 2: Create Glue Connections**

1.  In the AWS Console, go to **AWS Glue → Connections → Add
    connection**

2.  Select **JDBC connection**

3.  Configure for SQL Server:

    - JDBC URL:
      jdbc:sqlserver://\<hostname\>:\<port\>;databaseName=\<db\>

    - Enter username and password

    - Choose the VPC, subnet, and security group that can reach SQL
      Server

4.  Test the connection and save

5.  Repeat the same process for Redshift:

    - JDBC URL: jdbc:redshift://\<cluster-endpoint\>:5439/\<db\>

    - Enter username and password

    - Select the Redshift VPC/subnet/security group

6.  Test and save the Redshift connection

![A screenshot of a computer Description automatically
generated](media/image1.png){width="6.5in"
height="2.6131944444444444in"}

**Step 3: Catalog the Source Database with a Crawler**

1.  Go to **AWS Glue → Crawlers → Add crawler**

2.  Enter a crawler name (e g , sqlserver-crawler)

3.  Choose **JDBC connection**, then select the SQL Server connection
    created earlier

4.  Select the database/schema and tables you want to catalog

5.  Choose or create a Glue database (e g , sqlserver_db)

6.  Save and run the crawler

7.  Verify that the tables now appear in the **Glue Data Catalog**

![A screenshot of a computer Description automatically
generated](media/image2.png){width="6.5in" height="6.747222222222222in"}

Use the Glue connection from before

**Step 4: Create a Glue Job**

1.  Go to **AWS Glue → Jobs → Add job**

2.  Name your job (e g , sqlserver-to-redshift-job)

3.  Choose "Visual with a source and target" (or "Spark script" if you
    prefer coding)

4.  Select **SQL Server** (from the Data Catalog) as the source

5.  Select **Redshift** (via connection) as the target

6.  Glue will generate a mapping:

    - Verify columns and datatypes

    - Add transformations if needed (cleaning, filtering, joins, etc )

7.  Under Job details:

    - Assign an **IAM role** with access to Redshift, Glue, and

    - Set a **temporary S3 bucket** for staging

8.  Save the job

![A screenshot of a computer Description automatically
generated](media/image3.png){width="3.333798118985127in"
height="4.1047397200349955in"}

You'll need to fix the connection details and make sure the script is
transforming the data in the way you want

**Step 6: Run and Monitor**

1.  Run the Glue job

2.  Track progress in the **Runs tab** of the job

3.  Check **CloudWatch Logs** for errors

4.  Verify data in Redshift with a simple query (SELECT \* FROM
    \<table\>;)

**Part 2: Using AWS Database Migration Service (DMS)**

**Step 1: Create a Replication Instance**

1.  Go to **AWS DMS → Replication instances → Create replication
    instance**

2.  Enter a name (e g , dms-sqlserver-to-redshift)

3.  Choose an instance class (dms r5 large is common)

4.  Select the VPC and subnet group that can reach both SQL Server and
    Redshift

5.  Assign security groups

6.  Create the instance and wait until it's **Available**

![A screenshot of a computer Description automatically
generated](media/image4.png){width="6.5in" height="3.2in"}

**Step 2: Create Endpoints**

1.  Go to **AWS DMS → Endpoints → Create endpoint**

**Source (SQL Server):**

- Select "Source endpoint "

- Enter endpoint name, server name, port, database name, username,
  password

- Select replication instance and test connection

**Target (Redshift):**

- Select "Target endpoint "

- Enter cluster endpoint, port 5439, database name, username, password

- Test connection

![A screenshot of a computer Description automatically
generated](media/image5.png){width="6.5in"
height="3.4819444444444443in"}

**Step 3: Create a Migration Task**

1.  Go to **AWS DMS → Database migration tasks → Create task**

2.  Name the task (e g , task-sqlserver-to-redshift)

3.  Choose the replication instance, source endpoint, and target
    endpoint

4.  Select migration type:

    - **Full load** → one-time copy

    - **Full load + CDC** → copy and keep in sync

    - **CDC only** → just ongoing replication

5.  Configure table mappings (choose schemas/tables)

6.  Save the task

![A screenshot of a computer Description automatically
generated](media/image6.png){width="6.5in" height="2.842361111111111in"}

**Step 4: Run and Monitor**

1.  Start the migration task

2.  Monitor progress in the DMS console (task status, table statistics)

3.  Check CloudWatch for logs/errors

4.  Validate by querying Redshift
