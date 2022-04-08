# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class WeibospiderItem(scrapy.Item):
    id = scrapy.Field()
    #   用户id
    follow_id = scrapy.Field()
    #   该用户关注用户id
    follow_nick_name = scrapy.Field()
    #   该用户关注用户昵称
    follow_gender = scrapy.Field()
    #   关注用户性别
    statuses_count = scrapy.Field()
    #   发博数量
    follow_count = scrapy.Field()
    #   该用户/粉丝 关注人数
    followers_count = scrapy.Field()
    #   该用户/粉丝 粉丝数量
    type = scrapy.Field()
    #   当前item的类型
    verified = scrapy.Field()
    #   是否认证
    verified_reason = scrapy.Field()
    #   认证原因
    topic = scrapy.Field()
    #   该用户所属话题
    distance = scrapy.Field()
    #   该用户离初始节点有几跳
    father = scrapy.Field()
    #   该节点的父节点
