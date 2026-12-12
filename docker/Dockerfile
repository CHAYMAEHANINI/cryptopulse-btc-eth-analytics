FROM apache/airflow:2.10.5-python3.11

USER root
# The official Airflow image usually ships with Microsoft's ODBC Driver 18 and already has
# Microsoft's apt repository configured. Install the driver only if it is missing
# (do NOT add packages-microsoft-prod.deb again: it conflicts with the existing source).
RUN if ! odbcinst -q -d 2>/dev/null | grep -q "ODBC Driver 18 for SQL Server"; then \
      apt-get update \
      && ACCEPT_EULA=Y apt-get install -y --no-install-recommends unixodbc msodbcsql18 \
      && apt-get clean && rm -rf /var/lib/apt/lists/*; \
    fi

USER airflow
COPY requirements-airflow.txt /tmp/requirements-airflow.txt
RUN pip install --no-cache-dir -r /tmp/requirements-airflow.txt

# Fail the build early (with a clear message) if the ODBC driver is not available
RUN odbcinst -q -d | grep "ODBC Driver 18 for SQL Server"
