"""Platform adapters for content distribution."""

from orbiter.adapters.weixin import WeixinAdapter
from orbiter.adapters.xiaohongshu import XiaohongshuAdapter
from orbiter.adapters.twitter import TwitterAdapter
from orbiter.adapters.zhihu import ZhihuAdapter
from orbiter.adapters.linkedin import LinkedinAdapter
from orbiter.adapters.reddit import RedditAdapter

ALL_ADAPTERS = {
    "weixin": WeixinAdapter,
    "xiaohongshu": XiaohongshuAdapter,
    "twitter": TwitterAdapter,
    "zhihu": ZhihuAdapter,
    "linkedin": LinkedinAdapter,
    "reddit": RedditAdapter,
}
