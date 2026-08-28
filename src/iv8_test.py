import iv8

# loc = {
#     "ancestorOrigins": {},
#     "href": "https://www.nvsilverflume.gov/login",
#     "origin": "https://www.nvsilverflume.gov",
#     "protocol": "https:",
#     "host": "www.nvsilverflume.gov",
#     "hostname": "www.nvsilverflume.gov",
#     "port": "",
#     "pathname": "/login",
#     "search": "",
#     "hash": ""
# }
# loc = {
#     "ancestorOrigins": {},
#     "href": "https://www.imperva.com/",
#     "origin": "https://www.imperva.com",
#     "protocol": "https:",
#     "host": "www.imperva.com",
#     "hostname": "www.imperva.com",
#     "port": "",
#     "pathname": "/",
#     "search": "",
#     "hash": ""
# }
loc = {
    "ancestorOrigins": {},
    "href": "https://www.parisaeroport.fr/en/passengers/charles-de-gaulle-airport",
    "origin": "https://www.parisaeroport.fr",
    "protocol": "https:",
    "host": "www.parisaeroport.fr",
    "hostname": "www.parisaeroport.fr",
    "port": "",
    "pathname": "/en/passengers/charles-de-gaulle-airport",
    "search": "",
    "hash": ""
}
with iv8.JSContext(environment={
    "location": loc,
    "navigator": {
        "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36 Edg/151.0.0.0",
        "userAgentData": {
            "brands":[
                {
                    "brand": "Not=A?Brand",
                    "version": "99"
                },
                {
                    "brand": "Microsoft Edge",
                    "version": "151"
                },
                {
                    "brand": "Chromium",
                    "version": "151"
                }
            ],
            "mobile": False,
            "platform": "Windows"
        },
        "connection": {
            "rtt": 800
        }
    },
    "screen": {
        "width": 1536,
        "height": 864,
    }
},
# mode="debug",
# ignore_apis=["window._0x53a3", "window.atob", "window.decodeURIComponent","window.String","window._0x3a35"]
).with_devtools() as ctx:
    with open("Incapsula_Resource.js", "r", encoding="utf-8") as f:
        hook_js = """
            (function() {{
                const originalKeys = Object.keys;
                // 重写 Object.keys
                Object.keys = function(obj) {{
                    // 判断目标是否为 window 对象（或 window.window）
                    if (obj === window || obj === window.window) {{
                        // 返回一个长度为 TARGET_LENGTH 的数组
                        // 填充一些虚拟键名，避免其他代码迭代时拿到空值报错
                        const fakeKeys = new Array(275);
                        for (let i = 0; i < 275; i++) {{
                            fakeKeys[i] = 'hook_key_' + i;
                        }}
                        return fakeKeys;
                    }}
                    // 其他对象调用保持原样
                    return originalKeys(obj);
                }};
            }})();
        """
        ctx.eval(hook_js)
        ctx.eval("""
            // 保存原始方法
            const originalSubstr = String.prototype.substr;
            // 使用 wrapNative 包装 Hook 函数，伪装为原生代码
            const hookedSubstr = window.__iv8__.wrapNative(function(start, length) {
                if (start === 0 && length === 5){
                    window.__rc4_key = originalSubstr.call(this, start, length);
                }
                // 调用原始方法，注意 this 绑定
                return originalSubstr.call(this, start, length);
            }, 'substr');  // 第二个参数必须是函数名，用于 toString 显示
            // 替换原型方法
            String.prototype.substr = hookedSubstr;
        """)
        ctx.eval("document.cookie = 'incap_ses_177_2992908=clt7VdcOag7MJHbU1dR0AgyWj2oAAAAAr9Ql+goRzTUNmf/1SCsgEw==';")
        content = f.read()
        ctx.eval(content)
        print(ctx.eval("document.cookie").split(";")[1])
        print(ctx.eval("window.__rc4_key"))

