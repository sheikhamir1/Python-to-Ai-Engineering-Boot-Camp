import logging

# logging.warning("Low Disk Space")

# logging.basicConfig(level=logging.DEBUG)

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(levelname)s: %(message)s --%(name)s --%(filename)s"

# )
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s- %(levelname)s: %(message)s"

# )
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s: %(name)s: %(levelname)s: %(message)s",
#     filename="app.log",
#     filemode="w"
# )


# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s: %(name)s: %(levelname)s: %(message)s",
#     filename="app.log",
   
# )

# logging.debug("hello world")
# logging.info("Server started")
# logging.warning("GPU not detected, using CPU")
# logging.error("Database connection failed")
# logging.critical("Configuration file missing")

# try:
#     10 / 0
# except Exception:
#     logging.exception("Calculation failed")

# print(f"Inside test.py, __name__ is: {__name__}")

# logger = logging.getLogger(__name__)
# logger.info("Application started")

# -----------------------------------------------------------

# logger = logging.getLogger(__name__)
# logger.setLevel(logging.INFO)

# formatter = logging.Formatter(
#     "%(name)s: %(asctime)s %(levelname)s %(message)s"
# )

# # 1. File Handler (writes to app2.log)
# handler = logging.FileHandler("app2.log")
# handler.setFormatter(formatter)
# logger.addHandler(handler)

# # 2. Console Handler (prints to Terminal)
# console_handler = logging.StreamHandler()
# console_handler.setFormatter(formatter)
# logger.addHandler(console_handler)

# logger.info("Application Started")



# ----------------------------------------------------
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    "app.log",
    maxBytes="1_000_000",
    backupCount=5
)
