# 基于镜像基础
FROM python:3.8
  
# 设置代码文件夹工作目录 /app
WORKDIR /usr/src/app
COPY . .

# install requirements.txt
RUN pip install -r requirements.txt
  
CMD scrapy crawl weiboFeeder01