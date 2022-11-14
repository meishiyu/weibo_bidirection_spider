from scrapy.cmdline import execute
import sys
import os
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def progress_bar():
    scale = 10
    print("start".center(20, "+") + "\n")
    start = time.perf_counter()
    for i in range(scale + 1):
        a = "*" * i
        b = "." * (scale - i)
        c = (i / scale) * 100
        dur = start = time.perf_counter() - start
        print("\r{:<3.0f}%[{}->{}]".format(c, a, b), end="")
        time.sleep(0.1)
    print("\n\n" + "启动爬虫".center(20, "+"))


progress_bar()
execute(['scrapy', 'crawl', 'weiboFeeder01'])
