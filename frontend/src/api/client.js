import { tokenStore } from './tokenStore';
export { tokenStore } from './tokenStore';

const messages = {
  'Email already registered': 'این ایمیل قبلاً ثبت شده است. وارد حساب خود شوید.',
  'Invalid email or password': 'ایمیل یا رمز عبور درست نیست.',
  'Account is inactive': 'حساب شما غیرفعال است.',
  'Invalid or expired session': 'نشست شما پایان یافته است. دوباره وارد شوید.',
  'Document not found': 'کارنامه پیدا نشد یا متعلق به حساب شما نیست.',
  'File is too large': 'حجم فایل باید کمتر از ۱۰ مگابایت باشد.',
  'Unsupported file type': 'فرمت فایل پشتیبانی نمی‌شود.',
  'Unsupported image format': 'برای استخراج نمره، تصویر JPG یا PNG انتخاب کنید.',
  'Registration failed': 'ثبت‌نام انجام نشد. دوباره تلاش کنید.',
  'Report already confirmed': 'این کارنامه قبلاً تأیید و ذخیره شده است.',
  'Report not confirmed': 'درس‌های این کارنامه هنوز تأیید نشده‌اند.',
  'Career submission not found': 'اطلاعات شغلی تأییدشده‌ای برای حساب شما پیدا نشد.',
  'Assessment confirmation required': 'ارسال پاسخ‌های آزمون را تأیید کنید.',
  'Complete assessment before saving career profile': 'ابتدا آزمون را تکمیل و تأیید کنید؛ سپس پروفایل را ذخیره کنید.',
  'Assessment attempt already completed': 'این آزمون قبلاً ثبت شده است. برای تغییر پاسخ‌ها، آزمون جدید شروع کنید.',
  'Assessment version mismatch': 'نسخهٔ سؤال‌ها تغییر کرده است. صفحه را رفرش کنید و آزمون را دوباره انجام دهید.',
  'Every assessment question requires one answer': 'هر سؤال باید دقیقاً یک پاسخ داشته باشد.',
};
const base = import.meta.env.VITE_API_URL || '/api';

export async function request(path, options = {}) {
  const { body, blob, ...rest } = options;
  const token = tokenStore.get();
  let response;
  try {
    response = await fetch(`${base}${path}`, {
      ...rest,
      headers: { ...(body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
        ...(token ? { Authorization: `Bearer ${token}` } : {}), ...rest.headers },
      body: body instanceof FormData ? body : body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error('ارتباط با سرور برقرار نشد. اجرای بک‌اند و اتصال اینترنت را بررسی کنید.');
  }
  if (response.ok && blob) return response.blob();
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && token && tokenStore.get() === token) {
      window.dispatchEvent(new Event('session-expired'));
    }
    const detail = data?.detail;
    const message = Array.isArray(detail)
      ? path.startsWith('/users') || path.startsWith('/auth')
        ? 'اطلاعات فرم معتبر نیست. نام، ایمیل و طول رمز عبور را بررسی کنید.'
        : path.startsWith('/assessments') ? 'پاسخ‌های آزمون کامل نیست. به هر ۶۰ سؤال یک پاسخ بدهید.'
        : path.startsWith('/career') ? 'اطلاعات فرم شغلی معتبر نیست. فیلدهای ضروری، طول هر مورد و مقیاس معدل را بررسی کنید.'
        : 'اطلاعات درس‌ها کامل نیست. نام، واحد، نمره و سال تحصیلی را بررسی کنید.'
      : messages[detail] || (typeof detail === 'string' && detail.startsWith('Unsupported report layout')
        ? 'قالب این کارنامه هنوز پشتیبانی نمی‌شود. تصویر واضح و کامل دیگری انتخاب کنید.'
        : 'درخواست انجام نشد. دوباره تلاش کنید.');
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return data;
}
