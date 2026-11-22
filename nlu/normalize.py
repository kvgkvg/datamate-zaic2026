"""General Vietnamese chat spelling resource, with context-sensitive short forms."""
import re
import unicodedata


def fold(text):
    text = unicodedata.normalize('NFD', str(text).lower().replace('đ', 'd'))
    return ''.join(c for c in text if not unicodedata.combining(c))


# Language spellings only. Longer phrases precede single tokens.
LEXICON = {
    'hqua': 'hôm qua', 'hqa': 'hôm qua', 'bữa qua': 'hôm qua',
    'hnay': 'hôm nay', 'bữa nay': 'hôm nay', 'homnay': 'hôm nay',
    'homqua': 'hôm qua', 'hkia': 'hôm kia', 'bn': 'bao nhiêu',
    'bnhiu': 'bao nhiêu', 'bnhieu': 'bao nhiêu', 'bao nhiu': 'bao nhiêu',
    'nhiu': 'bao nhiêu', 'dthu': 'doanh thu', 'dt': 'doanh thu',
    'đh': 'đơn hàng', 'th': 'tháng', 'thg': 'tháng', 'ko': 'không',
    'k': 'không', 'hok': 'không', 'khong': 'không', 'hong': 'không',
    'hem': 'không', 'hông': 'không', 'đc': 'được', 'đk': 'được',
    'sp': 'sản phẩm', 'kh': 'khách hàng', 'nv': 'nhân viên',
    'ncc': 'nhà cung cấp', 'tr': 'triệu', 'trieu': 'triệu', 'vs': 'so với',
    'mik': 'mình', 'mk': 'mình', 'mjk': 'mình', 'mjn': 'mình',
    'tui': 'tôi', 'tớ': 'tôi', 'bik': 'biết', 'biet': 'biết',
    'r': 'rồi', 'rùi': 'rồi', 'ròi': 'rồi', 'roi': 'rồi',
    'lun': 'luôn', 'luon': 'luôn', 'ntn': 'như thế nào',
    'nào giờ': 'từ trước đến nay', 'j': 'gì', 'gi': 'gì',
    'gì z': 'gì vậy', 'sao z': 'sao vậy', 'thui': 'thôi',
    'thoi': 'thôi', 'okie': 'được', 'oke': 'được', 'tks': 'cảm ơn',
    'thanks': 'cảm ơn', 'cam on': 'cảm ơn', 'pls': 'làm ơn',
    'plz': 'làm ơn', 'ad': 'quản trị viên', 'ib': 'nhắn tin',
    'inbox': 'nhắn tin', 'rep': 'trả lời', 'mn': 'mọi người',
    'mng': 'mọi người', 'ngta': 'người ta', 'ng': 'người',
    'dc': 'được', 'dth': 'dễ thương', 'cx': 'cũng', 'cug': 'cũng',
    'trc': 'trước', 'truoc': 'trước', 'sau': 'sau', 'h': 'giờ',
    'bh': 'bây giờ', 'bjo': 'bây giờ', 'bgio': 'bây giờ',
    'sdt': 'số điện thoại', 'đt': 'điện thoại', 'sl': 'số lượng',
    'ttoan': 'thanh toán', 'ck': 'chuyển khoản', 'km': 'khuyến mãi',
    'tổng': 'tổng', 'tong': 'tổng', 'toongr': 'tổng', 'laf': 'là',
    'hangf': 'hàng',
}
DOMAIN = (
    'tháng tuần quý năm ngày doanh thu đơn khách hủy huỷ trả hàng sản phẩm '
    'nhân viên nhà cung cấp hôm nay qua kia này trước rồi gần nhất đầu đến hết '
    'tính từ trong so với cùng kỳ ngoái bao nhiêu phần trăm chênh lệch hơn kém '
    'tăng giảm ca sáng chiều thứ chủ nhật giờ tết tiền bán được cửa nhóm tháng là'
).split()
# Avoid accent-fold collisions (e.g. đt and dt): keep their intended lexical forms.
WORDS = {fold(k): v for k, v in LEXICON.items()}
WORDS.update({fold(w): w for w in DOMAIN})
WORDS.update({fold(w): w for w in ('doanh thu', 'đơn hàng', 'trả hàng', 'cửa hàng',
                                  'khách hàng', 'nhà cung cấp', 'nhân viên',
                                  'hôm nay', 'tháng này', 'tuần này', 'năm nay',
                                  'quý này', 'kỳ này', 'ngày này', 'tới nay', 'đến nay',
                                  'thu nợ', 'thu tiền', 'thu về')})
WORDS['dt'] = 'doanh thu'
PATTERN = re.compile(r'(?<!\w)(?:'+'|'.join(re.escape(k) for k in sorted(WORDS, key=len, reverse=True))+r')(?!\w)')


def normalize(text):
    text = unicodedata.normalize('NFC', str(text)).lower()
    text = re.sub(r'\s+', ' ', text).strip()
    # Number suffix k is a unit, standalone k is negation.
    text = re.sub(r'(?<=\d)\s*k\b', ' nghìn', text)
    # Accent-insensitive replacement uses the original offsets: Vietnamese NFC
    # accents occupy one codepoint each, so folding preserves these offsets.
    plain = fold(text)
    matches = list(PATTERN.finditer(plain))
    for m in reversed(matches):
        text = text[:m.start()]+WORDS[m.group()]+text[m.end():]
    text = re.sub(r'\b[zv](?=\s*[?.!]*$)', 'vậy', text)
    return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', text).strip())
