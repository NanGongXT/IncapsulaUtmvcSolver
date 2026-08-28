import requests
import base64
import random
from urllib.parse import quote
from loguru import logger
import iv8
# from curl_cffi import requests

class DumpCookieRc4Key:
    def __init__(self, file_path):
        self.file_path = file_path or "_Incapsula_Resource.js"

    def dump_key(self) -> str:
        with iv8.JSContext() as ctx:
            with open(self.file_path, "r", encoding="utf-8") as f:
                hook_string_substr_js = """
                    // 保存原始方法
                    const originalSubstr = String.prototype.substr;
                    // 使用 wrapNative 包装 Hook 函数，伪装为原生代码
                    const hookedSubstr = window.__iv8__.wrapNative(function(start, length) {
                        if (start === 0 && length === 5){
                            window.__b64str = this;
                            window.__rc4_key = originalSubstr.call(this, start, length);
                        }
                        // 调用原始方法，注意 this 绑定
                        return originalSubstr.call(this, start, length);
                    }, 'substr');  // 第二个参数必须是函数名，用于 toString 显示
                    // 替换原型方法
                    String.prototype.substr = hookedSubstr;
                """
                ctx.eval(hook_string_substr_js)
                ctx.eval(f.read())
                b64str = ctx.eval("window.__b64str")
                if not b64str:
                    logger.error("[DumpCookieRc4Key.dump_key] dump rc4 key fail")
                    return "dump fail"
                else:
                    return b64str

class GenUtmvc:
    def __init__(self, rc4_key: str, incap_ses: str):
        self.env_dict = {
            'navigator': True,
            'navigator.vendor': 'Google Inc.',
            'navigator.appName': 'Netscape',
            'navigator.plugins.length==0': False,
            'navigator.platform': 'Win32',
            'navigator.webdriver': False,
            'plugin_ext': 'no extention',
            'ActiveXObject': False,
            'webkitURL': True,
            '_phantom': False,
            'callPhantom': False,
            'chrome': True,
            'yandex': False,
            'opera': False,
            'opr': False,
            'safari': False,
            'awesomium': False,
            'puffinDevice': False,
            '__nightmare': False,
            'domAutomation': False,
            'domAutomationController': False,
            '_Selenium_IDE_Recorder': False,
            'document.__webdriver_script_fn': False,
            'document.$cdc_asdjflasutopfhvcZLmcfl_': False,
            'process.version': False,
            'global.require': False,
            'global.process': False,
            'WebAssembly': True,
            "require('fs')": False,
            'globalThis==global': 'cannot evaluate',
            'window.toString()': '[object Window]',
            'navigator.cpuClass': False,
            'navigator.oscpu': False,
            'navigator.connection': True,
            "navigator.language=='C'": False,
            'Object.keys(window).length': 286,
            'window.outerWidth==0': False,
            'window.outerHeight==0': False,
            'window.WebGLRenderingContext': True,
            'window.constructor.toString()': 'function Window() { [native code] }',
            "Boolean(typeof process !== 'undefined' && process.versions && process.versions.node)": False,
            'document.documentMode': None,
            'eval.toString().length': 33,
            'navigator.connection.rtt': 800,
            'deviceType': 'desktop',
            'screen.width': 1536,
            'screen.height': 864,
            'eoapi': False,
            'eoapi_VerifyThis': False,
            'eoapi_extInvoke': False,
            'eoWebBrowserDispatcher': False,
            'window.HIDDEN_CLASS': False,
            'navigator.mimeTypes.length==2': True,
            'navigator.plugins.length==2': False,
            'window.globalThis': True,
            'navigator.userAgentData.brands[0].brand': 'Not=A?Brand',
            'navigator.userAgentData.brands[1].brand': 'Microsoft Edge',
            'navigator.userAgentData.brands[2].brand': 'Chromium',
            "navigator.plugins['Microsoft Edge PDF Plugin']": False,
            'navigator.brave': False,
            'navigator.userAgentData.mobile': False,
            'navigator.userAgentData.platform': 'Windows',
            "'v25d9b57558773d538cc48eca706cb86e00f9ef771f43a2a330a2e010abe90a75'.toString()": 'v25d9b57558773d538cc48eca706cb86e00f9ef771f43a2a330a2e010abe90a75'
        }
        self.rc4_key = rc4_key or ""
        self.incap_ses = incap_ses or ""

    @staticmethod
    def rc4_init(key: bytes):
        """RC4 初始化 S 盒"""
        s_box = list(range(256))
        j = 0
        for i in range(256):
            j = (j + s_box[i] + key[i % len(key)]) & 0xFF
            s_box[i], s_box[j] = s_box[j], s_box[i]
        return s_box

    @staticmethod
    def rc4_crypt(data: bytes, key: bytes) -> bytes:
        """RC4 加解密（流密码，加解密同一函数）"""
        s_box = GenUtmvc.rc4_init(key)
        i = j = 0
        result = bytearray()
        for byte in data:
            i = (i + 1) & 0xFF
            j = (j + s_box[i]) & 0xFF
            s_box[i], s_box[j] = s_box[j], s_box[i]
            k = s_box[(s_box[i] + s_box[j]) & 0xFF]
            result.append(byte ^ k)
        return bytes(result)

    @staticmethod
    def base64_encode(plaintext: bytes) -> str:
        """Base64编码"""
        return base64.b64encode(plaintext).decode('utf-8')

    @staticmethod
    def base64_decode(cipher_b64: str) -> bytes:
        """Base64解码"""
        return base64.b64decode(cipher_b64)

    @staticmethod
    def convert_with_quote(fp_dict):
        parts = []
        for k, v in fp_dict.items():
            if v is None:
                v = 'undefined'
            elif isinstance(v, bool):
                v = str(v).lower()
            # safe 参数保留括号、单引号、点号等不编码
            k_encoded = quote(str(k), safe="().'")
            v_encoded = quote(str(v), safe="().'{}[]")  # 按你需要调整 safe
            parts.append(f"{k_encoded}%3D{v_encoded}")
        return ','.join(parts)

    @staticmethod
    def get_digest(fingerprint: str, incap_ses: str) -> str:
        def calc_ascii_sum(s):
            """计算字符串所有字符的 ASCII 码（ord）之和"""
            return sum(ord(c) for c in s)
        # 拼接后算总和，转成字符串返回
        combined = fingerprint + incap_ses
        return str(calc_ascii_sum(combined))

    @staticmethod
    def get_s(rc4_key: str, digest: str) -> str:
        result = ''
        for i in range(len(rc4_key)):
            # rc4_key 每个字符的 ASCII + digest 循环取字符的 ASCII
            char_code = ord(rc4_key[i]) + ord(digest[i % len(digest)])
            # 转成 16 进制字符串（等价于 JS 的 toString(16)）
            result += format(char_code, 'x')
        return result

    def get(self):
        d = GenUtmvc.get_digest(GenUtmvc.convert_with_quote(self.env_dict), self.incap_ses)
        s = GenUtmvc.get_s(self.rc4_key, d)
        return GenUtmvc.base64_encode(
            GenUtmvc.rc4_crypt(
                GenUtmvc.convert_with_quote(self.env_dict).encode("utf-8"),
                (self.rc4_key[0:5]).encode("utf-8")
            ) + (f",digest={d},s={s}").encode("utf-8")
        )

    def decode_utmvc(self,utmvc: str) -> str:
        if (not self.rc4_key):
            logger.warning("[GenUtmvc.decode_utmvc] rc4_key is None")
            return "decode fail"
        raw_data = GenUtmvc.base64_decode(utmvc)
        pos = raw_data.find(b'digest=')
        if pos == -1:
            logger.error(f"[GenUtmvc.decode_utmvc]没有找到 digest 标记")
            return "decode fail"
        else:
            # 前面的纯字节数据（bytes 类型）
            binary_part = raw_data[:pos]
            # 后面的文本数据（bytes 类型）
            text_part_bytes = raw_data[pos:]
            # 转成字符串
            text_part_str = text_part_bytes.decode('ascii')
            env_str = GenUtmvc.rc4_crypt(binary_part, (self.rc4_key[0:5]).encode("utf-8")).decode("utf-8")
            return f"{env_str}:::{text_part_str}"

class IncapSesCookieActivate:
    def __init__(self, domain: str, url_path: str, incap_ses: str, visid_incap: str):
        self.domain = domain or ""
        self.url_path = url_path or ""
        self.referer = ""
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0"
        self.proxy = None
        self.incap_ses = incap_ses or ""
        self.visid_incap = visid_incap or ""
        self.incap_res_path = "Incapsula_Resource.js"

        logger.debug(f"[init sdk] domain: {self.domain}, incap_ses: {self.incap_ses}, visid_incap: {self.visid_incap}")

    def download_incap_res(self):
        if not self.domain:
            logger.warning("[IncapSesCookieActivate.download_incap_res] domain is None")
            return
        if not self.url_path:
            logger.warning("[IncapSesCookieActivate.download_incap_res] url_path is None")
            return

        cookie = {
            "visid_incap_2439": self.visid_incap,
            "incap_ses_189_2439": self.incap_ses
        }

        headers = {
            'User-Agent': self.user_agent,
            'Accept-Encoding': "gzip, deflate",
            'sec-ch-ua-platform': "\"Windows\"",
            'sec-ch-ua': "\"Not=A?Brand\";v=\"99\", \"Microsoft Edge\";v=\"151\", \"Chromium\";v=\"151\"",
            'sec-ch-ua-mobile': "?0",
            'sec-fetch-site': "same-origin",
            'sec-fetch-mode': "no-cors",
            'sec-fetch-dest': "script",
            'referer': "https://www.imperva.com/?utm_medium=referral",
            'accept-language': "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
        }

        try:
            response = requests.get(
                f"https://{self.domain}/{self.url_path}",
                headers=headers,
                cookies=cookie,
                proxies=self.proxy
            )
            with open(self.incap_res_path, "w", encoding="utf-8") as f:
                f.write(response.text)
                logger.debug(f"[IncapSesCookieActivate.download_incap_res running] Incapsula_Resource.js download success")
        except Exception as e:
            logger.error(f"[IncapSesCookieActivate.download_incap_res except] error info: {e}")

    def get_result(self):
        if not self.incap_ses:
            logger.warning("[IncapSesCookieActivate.get_result] incap_ses is None")

        headers = {
            'User-Agent': self.user_agent,
            'Accept': "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
            'Accept-Encoding': "gzip, deflate",
            'sec-ch-ua-platform': "\"Windows\"",
            'sec-ch-ua': "\"Not=A?Brand\";v=\"99\", \"Microsoft Edge\";v=\"151\", \"Chromium\";v=\"151\"",
            'sec-ch-ua-mobile': "?0",
            'sec-fetch-site': "same-origin",
            'sec-fetch-mode': "no-cors",
            'sec-fetch-dest': "image",
            'referer': "https://www.imperva.com/?utm_medium=referral",
            'accept-language': "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
            'priority': "i",
        }

        params = {
            'SWKMTFSR': "1",
            'e': str(random.random())
        }

        rc4_key = DumpCookieRc4Key(self.incap_res_path).dump_key()
        if rc4_key == "dump fail":
            logger.warning("[IncapSesCookieActivate.get_result running] dump Rc4 key fail")
            return
        logger.success(f"[IncapSesCookieActivate.get_result running] dump Rc4 key success: {rc4_key}")
        utmvc = GenUtmvc(rc4_key, self.incap_ses).get()
        logger.success(f"[IncapSesCookieActivate.get_result running] utmvc gen success: {utmvc}")
        cookie = {
            "visid_incap_2439": self.visid_incap,
            "incap_ses_189_2439": self.incap_ses,
            "___utmvc": utmvc
        }

        try:
            response = requests.get(
                "https://www.imperva.com/_Incapsula_Resource",
                params=params,
                headers=headers,
                cookies=cookie,
                proxies=self.proxy
            )

            if response.status_code == 200 and response.text == "1":
                logger.success(f"[IncapSesCookieActivate.get_result running] incap_ses: {self.incap_ses}, visid_incap: {self.visid_incap}")
            else:
                logger.warning(f"[IncapSesCookieActivate.get_result running] activate fail incap_ses: {self.incap_ses}, visid_incap: {self.visid_incap}")
        except Exception as e:
            logger.error(f"[IncapSesCookieActivate.get_result except] error info: {e}")

if __name__ == '__main__':
    incap = IncapSesCookieActivate(
        "www.parisaeroport.fr",
        "/_Incapsula_Resource?SWJIYLWA=719d34d31c8e3a6e6fffd425f7e032f3&ns=5&cb=242143934",
        "SG2JIHkBOBM6rQbZ1dR0Ap3mkGoAAAAAL+2+mr0jihfdtrA56pRe3w==",
        "92g2uhg0SA+K0+jigYnv8p3mkGoAAAAAQUIPAAAAAAAhzFjl+gBRgdh5IPEMYkwD"
    )
    incap.download_incap_res()
    incap.get_result()
