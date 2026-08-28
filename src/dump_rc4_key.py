import iv8

class DumpCookieRc4Key:
    def __init__(self, file_path):
        self.file_path = file_path or "_Incapsula_Resource.js"

    def dump_key(self):
        with iv8.JSContext() as ctx:
            with open(self.file_path, "r", encoding="utf-8") as f:
                hook_string_substr_js = """
                    // 保存原始方法
                    const originalSubstr = String.prototype.substr;
                    // 使用 wrapNative 包装 Hook 函数，伪装为原生代码
                    const hookedSubstr = window.__iv8__.wrapNative(function(start, length) {
                        if (start === 0 && length === 5){
                            window.__str = this;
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
                print(ctx.eval("window.__rc4_key"))
                print(ctx.eval("window.__str"))

if __name__ == '__main__':
    file_path  = "Incapsula_Resource.js"
    dp = DumpCookieRc4Key(file_path)
    dp.dump_key()