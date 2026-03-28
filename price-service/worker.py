import time
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [price-worker] %(message)s")
logger = logging.getLogger(__name__)

logger.info("Price worker started. Polling for parse jobs...")

while True:
    # TODO: poll parse_job table, process pending jobs
    time.sleep(10)
