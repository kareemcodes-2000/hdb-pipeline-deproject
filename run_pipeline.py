import logging
import time 

from src import extract, transform, scrape_mrt, geocode, load # import the functions that i made in src that i want to run and load 

logging.basicConfig(
    level = logging.INFO, 
    format = "%(asctime)s %(levelname)s %(message)s", 
    handlers = [logging.FileHandler("pipeline.log"), logging.StreamHandler()], 
)

log = logging.getLogger("pipeline") 

# Call in the order of the scripts to run

STEPS = [
    ("extract", extract.main), 
    ("transform", transform.main), 
    ("scrape_mrt", scrape_mrt.main), 
    ("geocode", geocode.main), 
    ("load", load.main),
]

def main(): 
    start = time.time()
    for name, step in STEPS: 
        log.info("START %s", name)
        t = time.time()
        try:
            step()
        except Exception: 
            log.exception("failed at %s, stopping pipeline", name) 
            raise SystemExit(1) 
        log.info("Done %s in %.1fs", name, time.time() - t) 
    log.info("Pipeline finished in %.1fs", time.time() - start) 

if __name__ == "__main__": 
    main()