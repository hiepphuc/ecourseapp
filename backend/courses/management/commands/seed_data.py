import io
import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from courses.models import Category, Course, Lesson, Tag

ALL_TAGS = [
    "python",
    "django",
    "rest-api",
    "javascript",
    "react",
    "flutter",
    "machine-learning",
    "data-analysis",
    "mysql",
    "sql",
    "docker",
    "git",
    "figma",
    "ui-ux",
    "beginner",
    "intermediate",
    "advanced",
    "project-based",
]

SAMPLE_USERS = [
    ("giangvien01", "gv01@ecourse.local", "Minh", "Nguyen"),
    ("hocvien01", "hv01@ecourse.local", "An", "Tran"),
    ("hocvien02", "hv02@ecourse.local", "Binh", "Le"),
    ("hocvien03", "hv03@ecourse.local", "Chi", "Pham"),
    ("hocvien04", "hv04@ecourse.local", "Duy", "Hoang"),
]

# Mật khẩu chỉ dùng cho dữ liệu mẫu ở môi trường local/dev
DEV_USER_PASSWORD = "DevPass@123"

SEED_CATALOG = [
    {
        "name": "Lập trình Web & Backend",
        "code": "WEB & BACKEND",
        "bg_color": (27, 54, 93),
        "accent_color": (56, 189, 248),
        "courses": [
            {
                "code": "DJANGO",
                "subject": "Lập trình Web với Django",
                "description": "Xây dựng ứng dụng web hoàn chỉnh theo kiến trúc MVT với Django, MySQL và trang quản trị tùy biến.",
                "active": True,
                "days_ago": 160,
                "tags": ["python", "django", "mysql"],
                "lessons": [
                    "Tổng quan kiến trúc MVT và cấu trúc dự án",
                    "Thiết lập môi trường ảo và kết nối MySQL",
                    "Thiết kế Models, quan hệ và Migrations",
                    "Tùy biến Django Admin và hiển thị ảnh",
                    "Views, URLs và Template inheritance",
                    "Truy vấn ORM nâng cao và tối ưu N+1",
                    "Dự án cuối khóa: Triển khai module quản lý khóa học",
                ],
            },
            {
                "code": "DRF API",
                "subject": "Xây dựng REST API chuẩn thực tế",
                "description": "Thiết kế API theo chuẩn RESTful với phân trang, bộ lọc, xác thực và tài liệu hóa endpoint.",
                "active": True,
                "days_ago": 125,
                "tags": ["python", "django", "rest-api"],
                "lessons": [
                    "Nguyên tắc thiết kế RESTful API và HTTP status",
                    "Cài đặt Serializers và validate dữ liệu đầu vào",
                    "ViewSets, Routers và cấu trúc URL chuẩn",
                    "Tìm kiếm, lọc và phân trang danh sách",
                    "Xác thực người dùng và phân quyền endpoint",
                    "Viết kiểm thử tích hợp cho API",
                ],
            },
            {
                "code": "REACTJS",
                "subject": "ReactJS từ cơ bản đến nâng cao",
                "description": "Làm chủ component, Hooks, quản lý state và kết nối REST API cho giao diện single-page.",
                "active": True,
                "days_ago": 95,
                "tags": ["javascript", "react", "rest-api"],
                "lessons": [
                    "JSX, Props và tư duy chia nhỏ Component",
                    "State và vòng đời với useState, useEffect",
                    "Xử lý Form và hiển thị dữ liệu danh sách",
                    "Điều hướng trang với React Router",
                    "Kết nối Backend API và xử lý trạng thái loading/lỗi",
                ],
            },
        ],
    },
    {
        "name": "Lập trình Di động",
        "code": "MOBILE APP",
        "bg_color": (30, 64, 55),
        "accent_color": (52, 211, 153),
        "courses": [
            {
                "code": "FLUTTER",
                "subject": "Flutter cho người mới bắt đầu",
                "description": "Phát triển ứng dụng iOS và Android từ một codebase Dart duy nhất với Widget linh hoạt.",
                "active": True,
                "days_ago": 140,
                "tags": ["flutter", "rest-api"],
                "lessons": [
                    "Giới thiệu Dart và cấu trúc dự án Flutter",
                    "StatelessWidget, StatefulWidget và cây Widget",
                    "Bố cục giao diện với Row, Column và ListView",
                    "Điều hướng màn hình và truyền tham số",
                    "Gọi HTTP API và parse JSON bất đồng bộ",
                    "Xây dựng màn hình chi tiết khóa học hoàn chỉnh",
                ],
            },
            {
                "code": "REACT NATIVE",
                "subject": "Xây dựng ứng dụng đa nền tảng với React Native",
                "description": "Áp dụng kiến thức React để xây dựng ứng dụng di động cơ bản (khóa học tạm ngưng cập nhật).",
                "active": False,
                "days_ago": 190,
                "tags": ["javascript", "react"],
                "lessons": [
                    "Thiết lập môi trường Expo và trình giả lập",
                    "Thành phần giao diện lõi View, Text và ScrollView",
                    "Flexbox và responsive trên nhiều kích thước màn hình",
                    "Quản lý điều hướng Stack và Tab",
                ],
            },
        ],
    },
    {
        "name": "Khoa học dữ liệu & AI",
        "code": "DATA & AI",
        "bg_color": (68, 42, 92),
        "accent_color": (192, 132, 252),
        "courses": [
            {
                "code": "PYTHON DATA",
                "subject": "Python cho phân tích dữ liệu",
                "description": "Làm sạch, tổng hợp và trực quan hóa dữ liệu thực tế bằng Python kết hợp truy vấn SQL.",
                "active": True,
                "days_ago": 115,
                "tags": ["python", "data-analysis", "sql"],
                "lessons": [
                    "Thiết lập Jupyter và tư duy phân tích dữ liệu",
                    "Xử lý mảng số hiệu năng cao với NumPy",
                    "Đọc và làm sạch bảng dữ liệu với Pandas",
                    "GroupBy, Merge và xử lý dữ liệu thiếu",
                    "Trực quan hóa xu hướng với Matplotlib",
                    "Báo cáo tổng hợp từ nguồn dữ liệu SQL",
                ],
            },
            {
                "code": "ML INTRO",
                "subject": "Nhập môn Machine Learning",
                "description": "Nắm vững quy trình huấn luyện, đánh giá mô hình học có giám sát và không giám sát.",
                "active": True,
                "days_ago": 80,
                "tags": ["python", "machine-learning", "data-analysis"],
                "lessons": [
                    "Phân biệt Supervised và Unsupervised Learning",
                    "Tiền xử lý đặc trưng và chia tập Train/Test",
                    "Hồi quy tuyến tính và hàm mất mát",
                    "Phân loại dữ liệu với Decision Tree",
                    "Đánh giá mô hình bằng Precision, Recall và F1",
                ],
            },
            {
                "code": "ML PRACTICE",
                "subject": "Xây dựng mô hình dự đoán thực chiến",
                "description": "Thực hành bài toán dự đoán tỷ lệ hoàn thành khóa học từ dữ liệu hành vi người học.",
                "active": True,
                "days_ago": 45,
                "tags": ["python", "machine-learning"],
                "lessons": [
                    "Khám phá bộ dữ liệu người học (EDA)",
                    "Tạo đặc trưng hành vi học tập (Feature Engineering)",
                    "Huấn luyện và tinh chỉnh siêu tham số",
                    "Đóng gói mô hình phục vụ dự đoán",
                ],
            },
        ],
    },
    {
        "name": "Cơ sở dữ liệu & DevOps",
        "code": "DB & DEVOPS",
        "bg_color": (87, 45, 32),
        "accent_color": (251, 146, 60),
        "courses": [
            {
                "code": "MYSQL",
                "subject": "Thiết kế và tối ưu cơ sở dữ liệu MySQL",
                "description": "Chuẩn hóa lược đồ quan hệ, đánh chỉ mục và phân tích truy vấn chậm với EXPLAIN.",
                "active": True,
                "days_ago": 150,
                "tags": ["mysql", "sql"],
                "lessons": [
                    "Nguyên tắc thiết kế ERD và các dạng chuẩn 1NF-3NF",
                    "Ràng buộc khóa chính, khóa ngoại và UTF8MB4",
                    "Truy vấn JOIN, Subquery và CTE nâng cao",
                    "Cơ chế Index B-Tree và các lỗi thường gặp",
                    "Phân tích hiệu năng truy vấn bằng EXPLAIN",
                    "Sao lưu, phục hồi và quản trị giao dịch ACID",
                ],
            },
            {
                "code": "DOCKER GIT",
                "subject": "Docker và Git trong quy trình CI/CD",
                "description": "Quản lý mã nguồn nhóm bằng Git và đóng gói môi trường chạy đồng nhất với Docker.",
                "active": True,
                "days_ago": 70,
                "tags": ["docker", "git"],
                "lessons": [
                    "Chiến lược phân nhánh Git Flow và xử lý conflict",
                    "Kiến thức cốt lõi về Image, Container và Volume",
                    "Viết Dockerfile tối ưu kích thước cho ứng dụng Python",
                    "Phối hợp Django và MySQL bằng Docker Compose",
                    "Tự động chạy kiểm thử trên pipeline CI cơ bản",
                ],
            },
        ],
    },
    {
        "name": "Thiết kế UI/UX & Sản phẩm",
        "code": "UI/UX DESIGN",
        "bg_color": (31, 41, 55),
        "accent_color": (244, 114, 182),
        "courses": [
            {
                "code": "FIGMA",
                "subject": "Thiết kế giao diện thực hành với Figma",
                "description": "Sử dụng Auto Layout, Component và Design System để tạo prototype tương tác nhanh chóng.",
                "active": True,
                "days_ago": 105,
                "tags": ["figma", "ui-ux"],
                "lessons": [
                    "Hệ thống lưới, khoảng trắng và Typography cơ bản",
                    "Làm chủ Auto Layout cho giao diện linh hoạt",
                    "Tổ chức Component, Variants và Styles",
                    "Tạo luồng tương tác Prototype cho ứng dụng học tập",
                    "Bàn giao thiết kế chuẩn cho lập trình viên",
                ],
            },
            {
                "code": "PRODUCT",
                "subject": "Tư duy sản phẩm và Wireframing",
                "description": "Khóa học nền tảng về khảo sát người dùng và phác thảo luồng màn hình (đang biên tập lại).",
                "active": False,
                "days_ago": 200,
                "tags": ["ui-ux", "figma"],
                "lessons": [
                    "Xác định vấn đề người dùng và chân dung Persona",
                    "Vẽ User Flow cho hành trình đăng ký khóa học",
                    "Thiết kế Low-fidelity Wireframe nhanh",
                    "Kiểm thử khả năng sử dụng với người dùng thật",
                ],
            },
        ],
    },
]


def make_placeholder_image(
    title: str, subtitle: str, bg_color: tuple, accent_color: tuple
) -> ContentFile:
    img = Image.new("RGB", (640, 360), color=bg_color)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 18, 360], fill=accent_color)
    draw.rectangle([42, 42, 598, 318], outline=accent_color, width=2)
    font = ImageFont.load_default()
    draw.text((68, 140), title[:42], fill=(255, 255, 255), font=font)
    draw.text((68, 178), subtitle[:55], fill=(220, 225, 235), font=font)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue())


def build_lesson_content(course_subject: str, lesson_title: str, idx: int, total: int) -> str:
    return (
        f"Bài {idx}/{total} thuộc khóa học \"{course_subject}\".\n\n"
        f"1. Mục tiêu bài học:\n"
        f"- Hiểu rõ bản chất và cách áp dụng chủ đề \"{lesson_title}\".\n"
        f"- Tự triển khai được ví dụ minh họa trên môi trường local.\n\n"
        f"2. Nội dung trọng tâm:\n"
        f"Trình bày khái niệm cốt lõi, luồng xử lý thực tế và các lỗi thường gặp khi làm việc với "
        f"{lesson_title.lower()}.\n\n"
        f"3. Bài tập thực hành:\n"
        f"Hoàn thiện phần ghi chú và nộp kết quả thực hành trước khi chuyển sang bài tiếp theo."
    )


class Command(BaseCommand):
    help = "Chèn dữ liệu mẫu hợp lý cho Category, Tag, Course, Lesson và User."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Xóa toàn bộ Category, Course, Lesson, Tag (và ảnh seed_*) rồi tạo lại từ đầu. Không xóa User.",
        )

    def handle(self, *args, **options):
        random.seed(42)

        if options["reset"]:
            self.stdout.write(self.style.WARNING("Đang xóa dữ liệu khóa học cũ..."))
            # Xóa file ảnh seed_* trước khi xóa record DB
            for model in (Lesson, Course):
                for obj in model.objects.exclude(image="").only("id", "image"):
                    if "seed_" in obj.image.name:
                        obj.image.delete(save=False)

            # Xóa theo đúng thứ tự do Course.category dùng on_delete=PROTECT
            Lesson.objects.all().delete()
            Course.objects.all().delete()
            Category.objects.all().delete()
            Tag.objects.all().delete()

        now = timezone.now()
        counts = {
            "users_created": 0,
            "categories_created": 0,
            "tags_created": 0,
            "courses_created": 0,
            "lessons_created": 0,
        }

        with transaction.atomic():
            # 1. Tạo User mẫu (không đụng đến superuser)
            User = get_user_model()
            for username, email, first_name, last_name in SAMPLE_USERS:
                user, created = User.objects.get_or_create(
                    username=username,
                    defaults={
                        "email": email,
                        "first_name": first_name,
                        "last_name": last_name,
                        "is_staff": False,
                        "is_active": True,
                    },
                )
                if created:
                    user.set_password(DEV_USER_PASSWORD)
                    user.save(update_fields=["password"])
                    counts["users_created"] += 1

            # 2. Tạo Tag
            tags_map = {}
            for tag_name in ALL_TAGS:
                tag, created = Tag.objects.get_or_create(name=tag_name)
                tags_map[tag_name] = tag
                if created:
                    counts["tags_created"] += 1

            # 3. Tạo Category -> Course -> Lesson
            course_global_idx = 0
            for cat_data in SEED_CATALOG:
                category, cat_created = Category.objects.get_or_create(name=cat_data["name"])
                if cat_created:
                    counts["categories_created"] += 1

                bg_color = cat_data["bg_color"]
                accent_color = cat_data["accent_color"]

                for c_data in cat_data["courses"]:
                    course_global_idx += 1
                    course, c_created = Course.objects.get_or_create(
                        subject=c_data["subject"],
                        category=category,
                        defaults={
                            "description": c_data["description"],
                            "active": c_data["active"],
                        },
                    )
                    if c_created:
                        counts["courses_created"] += 1
                        course_created_at = now - timedelta(days=c_data["days_ago"])
                        Course.objects.filter(pk=course.pk).update(
                            created_date=course_created_at,
                            updated_date=min(
                                course_created_at + timedelta(days=random.randint(0, 3)),
                                now,
                            ),
                        )
                    else:
                        course_created_at = course.created_date or (
                            now - timedelta(days=c_data["days_ago"])
                        )

                    if (
                        c_created
                        or not course.image
                        or not course.image.storage.exists(course.image.name)
                    ):
                        img_file = make_placeholder_image(
                            title=f"COURSE {course_global_idx:02d} | {c_data['code']}",
                            subtitle=f"CATEGORY: {cat_data['code']}",
                            bg_color=bg_color,
                            accent_color=accent_color,
                        )
                        course.image.save(
                            f"seed_course_{course_global_idx:02d}.png",
                            img_file,
                            save=True,
                        )

                    lessons_list = c_data["lessons"]
                    total_lessons = len(lessons_list)

                    for l_idx, lesson_title in enumerate(lessons_list, start=1):
                        # Nếu khóa học inactive -> toàn bộ bài học inactive
                        # Nếu khóa học active và dài >= 6 bài -> để bài cuối làm bản nháp (inactive)
                        if not c_data["active"]:
                            lesson_active = False
                        elif total_lessons >= 6 and l_idx == total_lessons:
                            lesson_active = False
                        else:
                            lesson_active = True

                        lesson, l_created = Lesson.objects.get_or_create(
                            course=course,
                            subject=lesson_title,
                            defaults={
                                "content": build_lesson_content(
                                    c_data["subject"], lesson_title, l_idx, total_lessons
                                ),
                                "active": lesson_active,
                            },
                        )

                        if l_created:
                            counts["lessons_created"] += 1

                            # Gắn tag công nghệ + tag cấp độ hợp lý theo vị trí bài học
                            tag_names = list(c_data["tags"])
                            if l_idx <= 2:
                                tag_names.append("beginner")
                            elif l_idx < total_lessons:
                                tag_names.append("intermediate")
                            else:
                                tag_names.append("advanced")
                                if total_lessons >= 5:
                                    tag_names.append("project-based")
                            lesson.tags.set(
                                [tags_map[name] for name in dict.fromkeys(tag_names)]
                            )

                            lesson_created_at = min(
                                course_created_at + timedelta(days=l_idx * 4),
                                now - timedelta(hours=1),
                            )
                            Lesson.objects.filter(pk=lesson.pk).update(
                                created_date=lesson_created_at,
                                updated_date=min(
                                    lesson_created_at + timedelta(days=random.randint(0, 2)),
                                    now,
                                ),
                            )

                        if (
                            l_created
                            or not lesson.image
                            or not lesson.image.storage.exists(lesson.image.name)
                        ):
                            img_file = make_placeholder_image(
                                title=f"LESSON {course_global_idx:02d}.{l_idx:02d}",
                                subtitle=f"{cat_data['code']} | {c_data['code']}",
                                bg_color=bg_color,
                                accent_color=accent_color,
                            )
                            lesson.image.save(
                                f"seed_lesson_{course_global_idx:02d}_{l_idx:02d}.png",
                                img_file,
                                save=True,
                            )

        self.stdout.write(
            self.style.SUCCESS(
                "Hoàn tất seed dữ liệu mới: "
                f"{counts['users_created']} user, "
                f"{counts['categories_created']} category, "
                f"{counts['tags_created']} tag, "
                f"{counts['courses_created']} course, "
                f"{counts['lessons_created']} lesson."
            )
        )
        self.stdout.write(
            f"Tổng hiện có trong DB -> "
            f"Category: {Category.objects.count()} | "
            f"Tag: {Tag.objects.count()} | "
            f"Course: {Course.objects.count()} | "
            f"Lesson: {Lesson.objects.count()} | "
            f"User: {get_user_model().objects.count()}"
        )