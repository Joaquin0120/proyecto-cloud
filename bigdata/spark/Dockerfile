# Spark + conectores S3A (SeaweedFS) y JDBC (PostgreSQL)
FROM apache/spark:3.5.3
USER root
RUN apt-get update && apt-get -y upgrade && rm -rf /var/lib/apt/lists/*
ADD https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar /opt/spark/jars/
ADD https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar /opt/spark/jars/
ADD https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.4/postgresql-42.7.4.jar /opt/spark/jars/
RUN chmod 644 /opt/spark/jars/hadoop-aws-*.jar /opt/spark/jars/aws-java-sdk-bundle-*.jar /opt/spark/jars/postgresql-*.jar
COPY procesar.py /app/procesar.py
USER 185
