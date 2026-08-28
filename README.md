# Incapsula __utmvc cookie Generate

# Describe:
此项目用于生成Incapsula防护的utmvc cookie,并用此cookie激活incap_ses_xxx cookie.

# utmvc cookie加载流程:
tips: 当请求首页script标签中包含以下路径时,则代表存在utmvc cookie参与incap_ses_xxx cookie的激活
```html
<script src="/_Incapsula_Resource?SWJIYLWA={}&ns={}&cb={}"></script>
```
1.对此脚本进行get请求,会得到一段混淆的js,此js是动态变化的,除了逻辑不变,变量名和函数名都会变化,当浏览器执行此js时,便会生成utmvc的cookie.<br>
注意: utmvc cookie的生成需要incap_ses_xxx cookie的参与, incap_ses_xxx往往是请求首页时候响应下发的,但是下发的cookie 不能直接使用,需要进行激活.<br>

2.第二次get请求 <b>/_Incapsula_Resource</b>接口 激活incap_ses_xxx cookie<br>
需要带上如下cookie:
```python
cookie = {
    "visid_incap_2439": "......",
    "incap_ses_189_2439": "......",
    "___utmvc": "......"
}
```
请求第二次无论是否通过都会响应1<br>
请求这个接口之后,incap_ses_xxx_xxx cookie便激活可以使用.

# utmvc生成逻辑:
算法公式如下:
```javascript
key = "...";
rc4_key = key.substr(0,5);
base64( (RC4(env_str,rc4_key) + ",digest=" + d + ",s=" + s))
```
其中base64和rc4均为标准算法,难点在于rc4的key是动态的,随着第一次请求的js文件变化而变化.

d的生成逻辑:
```javascript
function get_digest(fingerprint, incap_ses) {
    // 计算单个字符串的 ASCII 码总和
    function calcAsciiSum(str) {
        var sum = 0;
        for (var i = 0; i < str.length; i++) {
            sum += str.charCodeAt(i);
        }
        return sum;
    }
    // 拼接后算总和，转成字符串返回
    var combined = fingerprint + incap_ses;
    return calcAsciiSum(combined).toString();
}
var digest = get_digest(env_str, incap_ses);
```
需要env_str和incap_ses_xxx_xxx cookie的参与

s的生成逻辑:
```javascript
function get_s(rc4_key, digest) {
    var result = '';
    for (var i = 0; i < rc4_key.length; i++) {
        var charCode = rc4_key.charCodeAt(i) + digest.charCodeAt(i % digest.length);
        result += charCode.toString(16);
    }
    return result;
}
var s = get_s(rc4_key, digest);
```
需要rc4_key和digest的参与

# 项目目录介绍:
```text
/src
├── main.py ---> 主程序
├── dump_rc4_key.py ---> dump rc4 key脚本
├── Incapsula_Resource.js ---> 原始文件
├── iv8_test.py ---> 使用iv8跑utmvc cookie示例
├── _Incapsula_Resource_final.js ---> 反混淆文件
README.md
```