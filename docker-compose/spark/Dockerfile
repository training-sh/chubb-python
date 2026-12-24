FROM apache/spark:3.5.9
USER root
RUN set -eu; cd /opt/spark/jars; \
    for artifact in \
      org/apache/hadoop/hadoop-azure/3.3.4 \
      org/apache/hadoop/hadoop-aws/3.3.4 \
      com/microsoft/azure/azure-storage/7.0.1 \
      org/eclipse/jetty/jetty-util/9.4.43.v20210629 \
      org/eclipse/jetty/jetty-util-ajax/9.4.43.v20210629 \
      io/delta/delta-spark_2.12/3.3.2 \
      io/delta/delta-storage/3.3.2 \
      org/apache/iceberg/iceberg-spark-runtime-3.5_2.12/1.10.0 \
      com/amazonaws/aws-java-sdk-bundle/1.12.262; do \
        path=${artifact%/*}; jar=${path##*/}-${artifact##*/}.jar; \
        curl -fsSL --retry 3 "https://repo.maven.apache.org/maven2/$artifact/$jar" -o "$jar"; \
    done
RUN python3 -m pip install --no-cache-dir notebook==7.4.7 ipykernel==6.30.1
RUN set -eu; cd /opt/spark/jars; \
    for artifact in \
      com/mysql/mysql-connector-j/8.4.0 \
      com/microsoft/sqlserver/mssql-jdbc/12.10.1.jre11 \
      org/mongodb/spark/mongo-spark-connector_2.12/10.5.0 \
      org/mongodb/mongodb-driver-sync/5.1.2 \
      org/mongodb/mongodb-driver-core/5.1.2 \
      org/mongodb/bson/5.1.2 \
      org/mongodb/bson-record-codec/5.1.2; do \
        path=${artifact%/*}; jar=${path##*/}-${artifact##*/}.jar; \
        curl -fsSL --retry 3 "https://repo.maven.apache.org/maven2/$artifact/$jar" -o "$jar"; \
    done
ENV PYTHONPATH=/opt/spark/python:/opt/spark/python/lib/py4j-0.10.9.7-src.zip
ENV PATH=/opt/spark/bin:$PATH SPARK_CONF_DIR=/tmp/spark-conf HOME=/tmp
WORKDIR /opt/spark/work-dir
COPY jupyter_server_config.py /etc/jupyter/jupyter_server_config.py
COPY start.py /opt/
USER 185
ENTRYPOINT ["python3", "/opt/start.py"]
EXPOSE 8888
CMD ["jupyter", "notebook", "--no-browser", "--ip=0.0.0.0", "--port=8888", "--ServerApp.root_dir=/notebooks"]
