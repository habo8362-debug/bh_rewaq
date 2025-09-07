from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from django.db import transaction
from openpyxl import load_workbook
from .models import StudentRecord


def home(request):
    return redirect('search')


@require_http_methods(["GET", "POST"])
def upload_excel(request):
    ctx = {"message": "", "error": ""}
    if request.method == "POST" and request.FILES.get("file"):
        try:
            wb = load_workbook(filename=request.FILES["file"], data_only=True)
            ws = wb.active

            def norm(s: str) -> str:
                return (s or "").replace("\u200f", "").replace("\u200e", "").strip()

            expected = ["م", "الرقم القومي", "رقم الجلوس", "المذهب", "الاسم"]

            # ابحث عن صف العناوين ضمن أول 5 صفوف غير فارغة
            header_row_index = None
            header_values = []
            for r_idx, row in enumerate(ws.iter_rows(min_row=1, max_row=5, values_only=True), start=1):
                values = [norm(str(v)) if v is not None else "" for v in row]
                if any(values):
                    header_values = values
                    header_row_index = r_idx
                    break

            if header_row_index is None:
                ctx["error"] = "الملف فارغ أو لا يحتوي على صف عناوين."
                return render(request, "upload.html", ctx)

            index_by_header = {norm(h): i for i, h in enumerate(header_values)}
            missing = [h for h in expected if norm(h) not in index_by_header]
            if missing:
                found = [h for h in header_values if h]
                ctx["error"] = f"صيغة الأعمدة غير صحيحة. الأعمدة المفقودة: {"، ".join(missing)}. العناوين الموجودة: {" | ".join(found)}"
                return render(request, "upload.html", ctx)

            col = {h: index_by_header[norm(h)] for h in expected}

            rows = []
            for row in ws.iter_rows(min_row=header_row_index + 1, values_only=True):
                if not row or not any(row):
                    continue
                get = lambda key: ("" if col[key] >= len(row) else row[col[key]])
                rows.append({
                    "serial_no": norm(str(get("م"))),
                    "national_id": norm(str(get("الرقم القومي"))).replace(" ", ""),
                    "seat_no": norm(str(get("رقم الجلوس"))),
                    "sect": norm(str(get("المذهب"))),
                    "full_name": norm(str(get("الاسم"))),
                })

            with transaction.atomic():
                StudentRecord.objects.all().delete()
                StudentRecord.objects.bulk_create([StudentRecord(**r) for r in rows], batch_size=1000)
            ctx["message"] = f"تم استيراد {len(rows)} سجل بنجاح."
        except Exception as e:
            ctx["error"] = f"حدث خطأ: {e}"
    return render(request, "upload.html", ctx)


def search(request):
    result = None
    error = ""
    q = request.GET.get("nid", "").strip()
    if q:
        result = StudentRecord.objects.filter(national_id=q).first()
        if not result:
            error = "لا توجد نتيجة لهذا الرقم القومي."
    return render(request, "search.html", {"q": q, "result": result, "error": error})

# Create your views here.
