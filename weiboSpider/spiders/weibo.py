import scrapy
from scrapy_redis.spiders import RedisSpider
from weiboSpider.utils.Logger import Logger
from scrapy.utils.project import get_project_settings
from weiboSpider.items import WeibospiderItem
from twisted.internet.error import DNSLookupError
from twisted.internet.error import TimeoutError, TCPTimedOutError


class WeiboSpider(RedisSpider):
    f_uid = ''
    father = ''
    # 记录当前爬取节点的父节点
    f_distance = 0
    name = 'weiboFeeder01'
    current_id = ''
    url = ''
    max_dis = get_project_settings().get('MAX_DIS')
    current_topic = get_project_settings().get('TOPIC')
    count = 0
    redis_key = 'weiboFeeder01:start_urls'
    my_logger = Logger(".\log.txt")

    def start_requests(self):
        for url in self.start_urls:
            self.count += 1
            self.current_id = str(url[36:])
            self.my_logger.info(url)
            self.my_logger.info("当前uid{}".format(self.current_id))
            yield scrapy.Request(url=url, callback=self.parse,
                                 meta={
                                     'cur_id': self.current_id,
                                 })

    def parse(self, response):
        try:
            jsonids = response.json()
            if response.meta.get('f_distance') is None:
                info = WeibospiderItem()
                info['id'] = str(jsonids['data']['userInfo']['id'])
                info['follow_nick_name'] = jsonids['data']['userInfo']['screen_name']
                info['follow_gender'] = jsonids['data']['userInfo']['gender']
                info['follow_count'] = jsonids['data']['userInfo']['follow_count']
                info['followers_count'] = jsonids['data']['userInfo']['followers_count']
                info['statuses_count'] = jsonids['data']['userInfo']['statuses_count']
                info['verified'] = jsonids['data']['userInfo']['verified']
                info['father'] = 'None'
                info['distance'] = self.f_distance
                if info['verified'] is True:
                    try:
                        info['verified_reason'] = jsonids['data']['userInfo']['verified_reason']
                    except KeyError as e:
                        self.my_logger.warn(e)
                        info['verified_reason'] = 'None'
                else:
                    info['verified_reason'] = ''
                info['type'] = 'root'
                info['topic'] = self.current_topic
                if response.meta.get('f_distance') is None:
                    self.f_distance = 0
                yield info
            distance = self.f_distance
            if response.meta.get('f_distance') is not None:
                distance = response.meta.get('f_distance')
            self.f_distance = distance
            uid = str(jsonids['data']['userInfo']['id'])
            follow_num = jsonids['data']['userInfo']['follow_count']
            print("关注数",follow_num)
            if str(follow_num).endswith(('亿', '万')):
                follow_num_page = 180
                # 请求次数为 2980/20+2 = 151
            else:
                follow_num_page = int(follow_num)
                if follow_num_page > 200:
                    follow_num_page = 180
            # self.redisConn.gray(uid)
            # 将节点归入，其邻居节点尚未完全发现的集合
            if int(follow_num_page) > 0:
                self.my_logger.info("进行到第{}轮".format(distance))
                self.my_logger.info("正在爬取{}关注的信息".format(uid))
                for i in range(1, (follow_num_page // 20) + 2):
                    jsontype = 'followers'
                    self.url = 'https://m.weibo.cn/api/container/getIndex?containerid=231051_-_' + jsontype + '_-_' + uid + '&page=' + str(
                        i)
                    yield scrapy.Request(url=self.url,
                                         errback=self.error_httpbin,
                                         callback=self.parse_info,
                                         meta={
                                             'cur_id': uid,
                                             'f_distance': distance,
                                             'count': i,
                                             'total': (follow_num_page // 20) + 1,
                                             'type': "关注",
                                         })
                    if i == (follow_num_page // 20) + 1:
                        self.my_logger.info("uid: {}关注的请求发送完毕".format(uid))
            # <-------------------------------粉丝------------------------------->
            # 获取粉丝数 11.2万 5555.2万 1.2亿
            # 6321 str 6321
            # str
            follower_num = jsonids['data']['userInfo']['followers_count']
            if str(follower_num).endswith(('亿', '万')):
                follower_since_id_max = 5000
                # 请求次数最大为 5000
            else:
                follower_since_id_max = int(follower_num)
                if follower_since_id_max > 5000:
                    follower_since_id_max = 5000
            if follower_since_id_max > 0:
                self.my_logger.info("进行到第{}轮".format(distance))
                self.my_logger.info("正在爬取{}粉丝的信息".format(uid))
                print(follower_since_id_max,"=====")
                for i in range(0, follower_since_id_max,20):
                    jsontype = 'fans'
                    self.url = 'https://m.weibo.cn/api/container/getIndex?containerid=231051_-_' + jsontype + '_-_' + uid + '&since_id=' + str(
                        i)
                    yield scrapy.Request(url=self.url,
                                         errback=self.error_httpbin,
                                         callback=self.parse_info,
                                         meta={
                                             'cur_id': uid,
                                             'f_distance': distance,
                                             'count': i,
                                             'total': (follower_since_id_max // 20) + 1,
                                             'type': "粉丝",
                                         })
                    if i == (follower_since_id_max // 20) :
                        self.my_logger.info("uid: {}粉丝的请求发送完毕".format(uid))
        except UnicodeDecodeError as e:
            self.my_logger.warn("未获取到数据原因如下")
            self.my_logger.warn(e)
        except KeyError as e:
            self.my_logger.warn("当前用户信息存在问题")

    def parse_info(self, response):
        try:
            jsonids = response.json()
            self.my_logger.info("正在爬取 {} ".format(response.meta.get('cur_id'))+response.meta.get('type'))
            for dic in jsonids['data']['cards'][-1]['card_group']:
                info = WeibospiderItem()
                info['id'] = response.meta.get('cur_id')
                try:
                    info['follow_id'] = str(dic['user']['id'])
                    self.f_uid = self.f_uid + str(info['follow_id']) + " "
                except TypeError:
                    self.my_logger.warn("此次请求未获取到f_uid")
                except KeyError as e:
                    self.my_logger.warn("获取数据异常")
                info['follow_nick_name'] = dic['user']['screen_name']
                info['follow_gender'] = dic['user']['gender']
                info['follow_count'] = dic['user']['follow_count']
                info['followers_count'] = dic['user']['followers_count']
                info['statuses_count'] = dic['user']['statuses_count']
                info['verified'] = dic['user']['verified']
                info['father'] = response.meta.get('cur_id')
                info['distance'] = response.meta.get('f_distance') + 1
                if info['verified'] == True:
                    try:
                        info['verified_reason'] = dic['user']['verified_reason']
                    except KeyError as e:
                        self.my_logger.warn("异常用户 {} 有认证标识但无认证原因")
                        info['verified_reason'] = 'None'
                else:
                    info['verified_reason'] = ''
                info['type'] = str(response.meta.get('type'))
                info['topic'] = self.current_topic
                yield info
                uid = str(info['follow_id'])
                url = 'https://m.weibo.cn/api/container/getIndex?type=uid&value=' + str(info['follow_id'])
                if info['distance'] <= self.max_dis - 1:
                    self.lastUid = uid
                    yield scrapy.Request(url=url,
                                         callback=self.parse,
                                         errback=self.error_httpbin,
                                         meta={
                                             'cur_id': uid,
                                             'f_distance': info['distance']
                                         })
        except IndexError as e:
            # 当前请求由于某种未知原因获取响应数据为空，将当前url重新加入队列重新获取响应数据。
            self.my_logger.error(e)
            self.my_logger.error("获取数据为空")
        except TypeError as e:
            self.my_logger.error("当前获取的数据异常")
        except UnicodeDecodeError as e:
            self.my_logger.warn("未获取到数据原因如下")
            self.my_logger.warn(e)

    # 用于处理TCP tle 问题 即被目标暂时封锁ip地址
    def error_httpbin(self, failure):
        # failure.request 就是Request对象，如果需要重试，直接yield即可
        # if failure.check(HttpError):
        # these exceptions come from HttpError spider middleware
        # you can get the non-200 response
        # response = failure.value.response
        # self.logger.error('HttpError on %s', response.url)

        if failure.check(DNSLookupError):
            self.my_logger.warn("DNSLookupError->DNS解析错误")
            # this is the original request
            request = failure.request
            yield request
        elif failure.check(TimeoutError, TCPTimedOutError):
            self.my_logger.warn("timeout->频繁的访问目标被拒绝")
            request = failure.request
            yield request
