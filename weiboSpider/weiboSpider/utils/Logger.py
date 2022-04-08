from datetime import datetime

"""
    单例模式实现日志功能
"""
class Singleton(object):
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(Singleton,cls).__new__(cls)
        return cls._instance

class Logger(Singleton):
    def __init__(self, file_name):
        self.filename = file_name

    def _write_log(self, level, msg):
        self.now = datetime.now()
        with open(self.filename, "a") as log_file:
            log_file.write("[{0}]: {1}\t\t{2}\n".format(level, msg, self.now.strftime("%Y-%m-%d, %H:%M:%S")))

    def critical(self, msg):
        self._write_log("CRITICAL", msg)

    def error(self, msg):
        self._write_log("ERROR", msg)

    def warn(self, msg):
        self._write_log("WARN", msg)

    def info(self, msg):
        self._write_log("INFO", msg)

    def debug(self, msg):
        self._write_log("DEBUG", msg)
