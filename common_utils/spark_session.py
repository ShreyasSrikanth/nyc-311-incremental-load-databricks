#==================================================
# Get the Spark session, so the other files can use it
#==================================================
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()

#==================================================
# Use UTC time, because the API gives its times in UTC
#==================================================
spark.conf.set("spark.sql.session.timeZone", "UTC")