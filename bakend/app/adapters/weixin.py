import re
import json
import random
import time
import httpx
from pathlib import Path
from urllib.parse import urlencode

from app.adapters.base import PlatformAdapter, AuthResult, PublishResult
from app.services.cookie import load_cookies, cookies_to_header


class WeixinAdapter(PlatformAdapter):
    platform_id = "weixin"
    platform_name = "微信公众号"

    HEADERS_BASE = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://mp.weixin.qq.com/",
    }

    def _get_headers(self) -> dict:
        cookies = load_cookies("weixin")
        if not cookies:
            return self.HEADERS_BASE
        return {**self.HEADERS_BASE, "Cookie": cookies_to_header(cookies)}

    def _get_cookie_value(self, name: str) -> str | None:
        raw = load_cookies("weixin")
        if not raw:
            return None
        for c in raw:
            if c.get("name") == name:
                return c.get("value")
        return None

    async def _fetch_tokens(self) -> dict | None:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            resp = await client.get(
                "https://mp.weixin.qq.com/",
                headers=self._get_headers(),
                timeout=15,
            )
            if resp.status_code != 200:
                return None
            html = resp.text
            t_match = re.search(r"t:\s*['\"](\w+)['\"]", html)
            if not t_match:
                t_match = re.search(r'token=(\d+)', str(resp.url))
            if not t_match:
                return None
            ticket_match = re.search(r"ticket:\s*['\"]([^'\"]+)['\"]", html)
            user_match = re.search(r"user_name:\s*['\"]([^'\"]+)['\"]", html)
            time_match = re.search(r"time:\s*['\"](\d+)['\"]", html)
            fp = self._get_cookie_value("_qimei_fingerprint")
            return {
                "token": t_match.group(1),
                "ticket": ticket_match.group(1) if ticket_match else "",
                "user_name": user_match.group(1) if user_match else "",
                "svr_time": int(time_match.group(1)) if time_match else int(time.time()),
                "fingerprint": fp or "",
            }

    async def check_auth(self) -> AuthResult:
        cookies = load_cookies("weixin")
        if not cookies:
            return AuthResult(ok=False, message="未找到微信公众号Cookie，请先导入")
        tokens = await self._fetch_tokens()
        if not tokens:
            return AuthResult(ok=False, message="无法获取token，Cookie可能已过期")
        return AuthResult(ok=True, message="已登录", account_name=tokens.get("user_name"))

    async def upload_image(self, image_path: str) -> str:
        tokens = await self._fetch_tokens()
        if not tokens:
            raise ValueError("无法获取token")
        path = Path(image_path)
        file_data = path.read_bytes()
        timestamp = int(time.time() * 1000)
        seq = timestamp
        file_name = f"{timestamp}.jpg"

        upload_url = (
            f"https://mp.weixin.qq.com/cgi-bin/filetransfer?action=upload_material"
            f"&f=json&scene=8&writetype=doublewrite&groupid=1"
            f"&ticket_id={tokens['user_name']}"
            f"&ticket={tokens['ticket']}"
            f"&svr_time={tokens['svr_time']}"
            f"&token={tokens['token']}"
            f"&lang=zh_CN&seq={seq}&t={random.random()}"
        )

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                upload_url,
                headers=self._get_headers(),
                data={
                    "type": "image/jpeg",
                    "id": str(timestamp),
                    "name": file_name,
                    "lastModifiedDate": time.strftime("%a %b %d %Y %H:%M:%S GMT+0800"),
                    "size": str(len(file_data)),
                },
                files={"file": (file_name, file_data, "image/jpeg")},
                timeout=30,
            )
            resp.raise_for_status()
            result = resp.json()
            if result.get("base_resp", {}).get("err_msg") != "ok":
                raise ValueError(result.get("base_resp", {}).get("err_msg", "上传失败"))
            return result.get("cdn_url", "")

    def _inline_css(self, html: str) -> str:
        import css_inline
        return css_inline.inline(html)

    def _remove_external_links(self, html: str) -> str:
        return re.sub(
            r'<a\s+[^>]*href=["\'](https?://(?!mp\.weixin\.qq\.com)[^"\']+)["\'][^>]*>(.*?)</a>',
            r'\2',
            html,
            flags=re.DOTALL,
        )

    async def publish(self, article: dict, draft: bool = True) -> PublishResult:
        tokens = await self._fetch_tokens()
        if not tokens:
            return PublishResult(success=False, error="无法获取token")

        title = article["title"][:64]
        content = article["content_html"]
        content = self._remove_external_links(content)
        content = self._inline_css(content)
        uploaded_urls = article.get("uploaded_image_urls", [])

        fingerprint = tokens.get("fingerprint") or ""
        rand = str(random.random())

        cover_url = uploaded_urls[0] if uploaded_urls else ""

        form_data = {
            "token": tokens["token"],
            "lang": "zh_CN",
            "f": "json",
            "ajax": "1",
            "fingerprint": fingerprint,
            "random": rand,
            "AppMsgId": "",
            "count": "1",
            "data_seq": "0",
            "operate_from": "Chrome",
            "isnew": "0",
            "articlenum": "1",
            "pre_timesend_set": "0",
            "is_finder_video0": "0",
            "finder_draft_id0": "0",
            "applyori0": "0",
            "ad_video_transition0": "",
            "can_reward0": "0",
            "pay_gifts_count0": "0",
            "reward_reply_id0": "",
            "related_video0": "",
            "is_video_recommend0": "-1",
            "title0": title,
            "is_user_title0": "",
            "author0": tokens.get("user_name", ""),
            "writerid0": "0",
            "fileid0": "",
            "digest0": article.get("summary", "")[:120],
            "auto_gen_digest0": "1",
            "content0": content,
            "sourceurl0": "",
            "last_choose_cover_from0": "0",
            "need_open_comment0": "1",
            "only_fans_can_comment0": "0",
            "only_fans_days_can_comment0": "0",
            "reply_flag0": "2",
            "not_pay_can_comment0": "0",
            "auto_elect_comment0": "1",
            "auto_elect_reply0": "1",
            "option_version0": "5",
            "open_fansmsg0": "0",
            "cdn_url0": cover_url,
            "cdn_235_1_url0": cover_url,
            "cdn_16_9_url0": cover_url,
            "cdn_3_4_url0": cover_url,
            "cdn_1_1_url0": cover_url,
            "cdn_finder_url0": "",
            "cdn_video_url0": "",
            "cdn_url_back0": "",
            "crop_list0": "",
            "app_cover_auto0": "1" if cover_url else "0",
            "music_id0": "",
            "video_id0": "",
            "voteid0": "",
            "voteismlt0": "",
            "supervoteid0": "",
            "super_vote_id0": "",
            "vid_type0": "",
            "show_cover_pic0": "1" if cover_url else "0",
            "copyright_type0": "0",
            "is_cartoon_copyright0": "0",
            "copyright_img_list0": json.dumps({"max_width": 586, "img_list": []}),
            "releasefirst0": "",
            "platform0": "",
            "reprint_permit_type0": "",
            "allow_fast_reprint0": "0",
            "allow_reprint0": "",
            "allow_reprint_modify0": "",
            "original_article_type0": "",
            "ori_white_list0": "",
            "video_ori_status0": "",
            "hit_nickname0": "",
            "free_content0": "",
            "fee0": "0",
            "ad_id0": "",
            "guide_words0": "",
            "is_share_copyright0": "0",
            "share_copyright_url0": "",
            "source_article_type0": "",
            "reprint_recommend_title0": "",
            "reprint_recommend_content0": "",
            "share_page_type0": "0",
            "share_imageinfo0": json.dumps({"list": []}),
            "share_video_id0": "",
            "dot0": "{}",
            "share_voice_id0": "",
            "share_finder_audio_username0": "",
            "share_finder_audio_exportid0": "",
            "mmlistenitem_json_buf0": "",
            "insert_ad_mode0": "",
            "categories_list0": "[]",
            "compose_info0": json.dumps({"list": [{"blockIdx": 1, "imgList": [], "text": content}]}, ensure_ascii=False),
            "is_pay_subscribe0": "0",
            "pay_fee0": "",
            "pay_preview_percent0": "",
            "pay_desc0": "",
            "pay_album_info0": "",
            "appmsg_album_info0": json.dumps({"appmsg_album_infos": []}),
            "can_insert_ad0": "1",
            "open_keyword_ad0": "0",
            "open_comment_ad0": "1",
            "audio_info0": json.dumps({"audio_infos": []}),
            "danmu_pub_type0": "0",
            "mp_video_info0": json.dumps({"list": []}),
            "appmsg_danmu_pub_type0": "",
            "is_set_sync_to_finder0": "0",
            "sync_to_finder_cover0": "",
            "sync_to_finder_cover_source0": "",
            "import_to_finder0": "0",
            "import_from_finder_export_id0": "",
            "style_type0": "3",
            "sticker_info0": json.dumps({"is_stickers": 0, "common_stickers_num": 0, "union_stickers_num": 0, "sticker_id_list": [], "has_invalid_sticker": 0}),
            "new_pic_process0": "0",
            "disable_recommend0": "0",
            "claim_source_type0": "",
            "is_user_no_claim_source0": "0",
            "msg_index_id0": "",
            "convert_to_image_share_page0": "",
            "convert_from_image_share_page0": "",
            "incontent_ad_count0": "0",
            "multi_picture_cover0": "0",
            "title_gen_type0": "0",
            "req": json.dumps({
                "idx_infos": [{
                    "save_old": 0,
                    "cps_info": {"cps_import": 0},
                    "red_packet_cover_list": {},
                    "podcast_task_info": None,
                    "claim_source": {},
                    "line_info": {"is_appmsg_flag": 0, "scene": 2},
                    "window_product": {},
                    "link_info": {},
                    "appmsg_link": {},
                    "weapp_link": {},
                    "yqj_info": {},
                    "ai_pic_info": {"ai_pic_id": []},
                    "single_video_snap_card": {},
                    "product_activity": {},
                    "footer_gift_activity": {},
                    "footer_common_shops": [],
                    "location": {}
                }],
                "appmsg_id": 0,
                "is_use_flag": 0,
                "template_version": "50220046"
            }),
            "remind_flag": "null",
            "is_auto_type_setting": "3",
            "save_type": "0" if draft else "1",
            "isneedsave": "0",
        }

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://mp.weixin.qq.com/cgi-bin/operate_appmsg?t=ajax-response&sub=create&type=77",
                headers=self._get_headers(),
                data=form_data,
                timeout=15,
            )
            resp.raise_for_status()
            result = resp.json()
            ret = result.get("base_resp", {}).get("ret", -1)
            if ret == -6 or ret == -8:
                return PublishResult(success=False, error="需要验证码，请手动登录公众号后台")
            if ret == -99:
                return PublishResult(success=False, error="正文字数超限")
            if ret == 412:
                return PublishResult(success=False, error="包含非法外链")
            if ret == 64702:
                return PublishResult(success=False, error="标题超过64字")
            if ret == 64703:
                return PublishResult(success=False, error="摘要超过120字")
            if ret != 0:
                return PublishResult(success=False, error=result.get("base_resp", {}).get("err_msg", "发布失败"))

            app_msg_id = result.get("appMsgId") or result.get("app_msg_id")
            return PublishResult(
                success=True,
                post_id=str(app_msg_id) if app_msg_id else None,
                post_url=f"https://mp.weixin.qq.com/cgi-bin/editnews?t=media/appmsg_edit&action=edit&type=77&appmsgid={app_msg_id}" if app_msg_id else None,
            )
