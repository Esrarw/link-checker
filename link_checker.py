import concurrent.futures
import requests
from colorama import Fore, Style, init

# تهيئة ألوان الـ Terminal
init(autoreset=True)

# قائمة الروابط المراد فحصها (يمكنك تعديلها أو قراءتها من ملف)
urls_to_check = [
    "https://github.com",
    "https://google.com",
    "https://httpbin.org/status/404",
    "https://httpbin.org/status/500",
    "https://invalid-domain-test-123.com",
]


def check_url(url, timeout=5):
    """فحص حالة رابط واحد وعرض النتيجة بالألوان"""
    # إضافة https للرابط إذا لم يكن يحتوي عليها
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        # إرسال طلب HEAD أسرع بكثير من GET لأنه لا يحمّل محتوى الصفحة بالكامل
        response = requests.head(url, allow_redirects=True, timeout=timeout)
        status = response.status_code

        if 200 <= status < 300:
            print(
                f"[{Fore.GREEN}SUCCESS{Style.RESET_ALL}] ({status}) {url} -> الرابط يعمل بنجاح"
            )
            return url, True, status
        elif 300 <= status < 400:
            print(
                f"[{Fore.CYAN}REDIRECT{Style.RESET_ALL}] ({status}) {url} -> تحويل الرابط"
            )
            return url, True, status
        else:
            print(
                f"[{Fore.RED}BROKEN{Style.RESET_ALL}] ({status}) {url} -> رابط مكسور أو غير متاح"
            )
            return url, False, status

    except requests.exceptions.RequestException as e:
        print(
            f"[{Fore.RED}FAILED{Style.RESET_ALL}] {url} -> خطأ في الاتصال أو النطاق غير موجود"
        )
        return url, False, None


def run_checker(urls, max_workers=5):
    """تشغيل الفحص على قائمة الروابط بالتوازي لزيادة السرعة"""
    print(f"\n{Fore.YELLOW}=== جاري بدء فحص الروابط ==={Style.RESET_ALL}\n")

    results = {"working": 0, "broken": 0}

    # استخدام التوازي لمعالجة عدة روابط معاً بدلاً من الانتظار واحدة تلو الأخرى
    with concurrent.futures.ThreadPoolExecutor(
        max_workers=max_workers
    ) as executor:
        futures = [executor.submit(check_url, url) for url in urls]

        for future in concurrent.futures.as_completed(futures):
            _, is_working, _ = future.result()
            if is_working:
                results["working"] += 1
            else:
                results["broken"] += 1

    # طباعة ملخص النتائج
    print(f"\n{Fore.YELLOW}=== ملخص الفحص ==={Style.RESET_ALL}")
    print(f"إجمالي الروابط: {len(urls)}")
    print(f"{Fore.GREEN}الروابط الشغالة: {results['working']}{Style.RESET_ALL}")
    print(f"{Fore.RED}الروابط المكسورة: {results['broken']}{Style.RESET_ALL}\n")


if __name__ == "__main__":
    run_checker(urls_to_check)