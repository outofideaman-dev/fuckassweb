from app.extensions import db
from app.models import (
    Course,
    CourseAssessment,
    CourseGoal,
    CourseMainContentItem,
    CourseOutcome,
    CourseRegulationItem,
    CourseResource,
    CourseVersion,
    Department,
    Lecturer,
    LessonPlan,
)
from app.services.search_service import invalidate_course_search_index_cache


def seed_sample_data() -> None:
    """Seed a small but coherent dataset for local development."""
    if Department.query.first():
        return

    departments = [
        Department(code="CNTT", name="Khoa Công nghệ thông tin", address="Tòa A1"),
        Department(code="HTTT", name="Khoa Hệ thống thông tin", address="Tòa A2"),
        Department(code="KHMT", name="Khoa Khoa học máy tính", address="Tòa B1"),
    ]
    db.session.add_all(departments)
    db.session.flush()

    lecturers = [
        Lecturer(full_name="Nguyễn Văn An", email="an@example.edu", department=departments[0]),
        Lecturer(full_name="Trần Thị Bình", email="binh@example.edu", department=departments[0]),
        Lecturer(full_name="Lê Quốc Cường", email="cuong@example.edu", department=departments[1]),
    ]
    db.session.add_all(lecturers)
    db.session.flush()

    courses = [
        Course(
            course_code="CNTT1116",
            name_vi="Nhập môn Công nghệ thông tin",
            name_en="Introduction to Information Technology",
            training_level="Đại học",
            department=departments[0],
            credits=3,
            class_hours=30,
            self_study_hours=60,
            description="Học phần Nhập môn Công nghệ thông tin (CNTT) cung cấp kiến thức tổng quan về CNTT, hệ thống thông tin, máy tính điện tử, phần cứng, phần mềm và giải quyết bài toán bằng máy tính. Học phần cũng giúp sinh viên rèn luyện tư duy và khả năng tự học với các nội dung cơ bản của tin học văn phòng và lập trình Python.",
            main_content="Legacy fallback: Tổng quan CNTT; Biểu diễn dữ liệu; Tổ chức hệ thống máy tính; Hệ điều hành; Word; Excel; PowerPoint; Python.",
            regulations="Legacy fallback: sinh viên cần tham gia đầy đủ và hoàn thành bài tập.",
        ),
        Course(
            course_code="CNTT2203",
            name_vi="Cơ sở dữ liệu",
            name_en="Database Systems",
            training_level="Đại học",
            department=departments[0],
            credits=3,
            class_hours=30,
            practice_hours=15,
            self_study_hours=60,
            description="Học phần về mô hình dữ liệu và SQL.",
            main_content="ERD, quan hệ, SQL, chuẩn hóa và giao dịch.",
            regulations="Khuyến khích lập nhóm và làm bài tập lớn.",
        ),
        Course(
            course_code="HTTT2301",
            name_vi="Phân tích thiết kế hệ thống",
            name_en="Systems Analysis and Design",
            training_level="Đại học",
            department=departments[1],
            credits=3,
            class_hours=30,
            self_study_hours=60,
            description="Học phần về quy trình phân tích và thiết kế hệ thống.",
            main_content="Khảo sát nghiệp vụ, use case, UML, prototype.",
            regulations="Có bài tập lớn cuối kỳ.",
        ),
    ]
    db.session.add_all(courses)
    db.session.flush()

    courses[1].prerequisites.append(courses[0])
    courses[2].prerequisites.append(courses[0])

    version_1 = CourseVersion(
        course=courses[0],
        version_name="2025.1",
        adjusted_time="Tháng 6 năm 2024",
        decision_note="",
        is_current=True,
        regulation_exam_requirement="Điểm chuyên cần đạt từ 5 trở lên (theo quy định chung của Trường).\nCách đánh giá điểm chuyên cần: xem Phụ lục 2, rubric 1.",
        regulation_attendance_requirement="Học viên có trách nhiệm tham dự đầy đủ các buổi học.\nTrong trường hợp nghỉ học do lý do bất khả kháng thì cần chủ động tìm hiểu kiến thức thông qua tài liệu được giảng viên cung cấp và các tài liệu khác được yêu cầu đọc.",
        regulation_behavior_requirement="Học phần được thực hiện trên nguyên tắc tôn trọng người học và người giảng.\nGhi chép đầy đủ, tham gia trả lời câu hỏi.\nĐọc trước tài liệu được yêu cầu.\nLàm các bài tập về nhà.\nKhông làm ồn, gây ảnh hưởng đến người khác, không ăn trong quá trình học.\nLaptop, máy tính bảng, điện thoại di động chỉ được sử dụng cho mục đích ghi chép bài giảng, tính toán phục vụ học tập, tuyệt đối không dùng vào mục đích khác.",
        lecturers=[lecturers[0], lecturers[1]],
    )
    version_2 = CourseVersion(
        course=courses[1],
        version_name="2025.1",
        adjusted_time="2025-08",
        decision_note="Cập nhật nội dung SQL và giao dịch",
        is_current=True,
        lecturers=[lecturers[1]],
    )
    version_3 = CourseVersion(
        course=courses[2],
        version_name="2025.1",
        adjusted_time="2025-08",
        decision_note="Bản mô tả chuẩn cho khối HTTT",
        is_current=True,
        lecturers=[lecturers[2]],
    )
    db.session.add_all([version_1, version_2, version_3])
    db.session.flush()

    db.session.add_all(
        [
            CourseMainContentItem(course_version=version_1, sort_order=1, content="Tổng quan về máy tính điện tử, CNTT, mạng máy tính, phần cứng phần mềm"),
            CourseMainContentItem(course_version=version_1, sort_order=2, content="Biểu diễn dữ liệu: hệ đếm, biểu diễn số nguyên, số thực, kí tự, âm thanh, hình ảnh"),
            CourseMainContentItem(course_version=version_1, sort_order=3, content="Tổ chức của hệ thống máy tính: CPU, hệ thống vào ra, liên kết hệ thống, bộ nhớ"),
            CourseMainContentItem(course_version=version_1, sort_order=4, content="Hệ điều hành, hệ điều hành Windows"),
            CourseMainContentItem(course_version=version_1, sort_order=5, content="Ứng dụng soạn thảo văn bản Microsoft Word"),
            CourseMainContentItem(course_version=version_1, sort_order=6, content="Ứng dụng bảng tính Microsoft Excel"),
            CourseMainContentItem(course_version=version_1, sort_order=7, content="Ứng dụng trình chiếu Microsoft PowerPoint"),
            CourseMainContentItem(course_version=version_1, sort_order=8, content="Ngôn ngữ lập trình Python"),

            CourseRegulationItem(course_version=version_1, sort_order=1, title="10.4. Quy định về nộp bài tập lớn", content="Thực hiện theo hướng dẫn cụ thể của giảng viên phụ trách học phần."),

            CourseResource(course_version=version_1, sort_order=1, resource_type="textbook", title="Giáo trình 1", content="Trần Đình Khang (2012) Giáo trình Tin học Đại Cương, Nhà xuất bản Trường Đại Học Bách Khoa Hà Nội."),
            CourseResource(course_version=version_1, sort_order=2, resource_type="textbook", title="Giáo trình 2", content="Nguyễn Quang Trung (2020) Giáo trình Tin học Đại Cương, Nhà xuất bản đại học quốc gia Hà Nội."),
            CourseResource(course_version=version_1, sort_order=3, resource_type="textbook", title="Giáo trình 3", content="Bùi Việt Hà (2020), Giáo trình Python cơ bản, Nhà xuất bản Đại học quốc gia Hà Nội."),
            CourseResource(course_version=version_1, sort_order=4, resource_type="reference", title="Tài liệu khác 1", content="Slide bài giảng tin học văn phòng, Cao Thị Thu Hương Trung tâm đào tạo và tư vấn CNTT, Viện CNTT&KTS, KTQD"),
            CourseResource(course_version=version_1, sort_order=5, resource_type="reference", title="Tài liệu khác 2", content="https://docs.python.org"),
            CourseResource(course_version=version_1, sort_order=6, resource_type="software", title="Windows", content=""),
            CourseResource(course_version=version_1, sort_order=7, resource_type="software", title="Office 365", content=""),
            CourseResource(course_version=version_1, sort_order=8, resource_type="software", title="Pycharm", content=""),

            CourseGoal(course_version=version_1, sort_order=1, goal_code="CG1", description="Học phần cung cấp cho người học các kiến thức nền tảng về CNTT, hệ thống thông tin, phần cứng, phần mềm, dữ liệu và lập trình Python.", program_outcome=""),
            CourseGoal(course_version=version_1, sort_order=2, goal_code="CG2", description="Rèn luyện tư duy, kỹ năng đọc hiểu tài liệu và sử dụng các phần mềm thông dụng.", program_outcome=""),
            CourseGoal(course_version=version_1, sort_order=3, goal_code="CG3", description="Phát triển năng lực giải quyết vấn đề độc lập và làm việc theo nhóm.", program_outcome=""),

            CourseOutcome(course_version=version_1, sort_order=1, clo_code="CLO1.1", description="Trình bày được các khái niệm cơ bản.", level="2", goal_code="CG1", outcome_group="Kiến thức"),
            CourseOutcome(course_version=version_1, sort_order=2, clo_code="CLO1.2", description="Mô tả được các thành phần của hệ thống máy tính điện tử.", level="2", goal_code="CG1", outcome_group="Kiến thức"),
            CourseOutcome(course_version=version_1, sort_order=3, clo_code="CLO1.3", description="Sử dụng được các ứng dụng tin học văn phòng Word, Excel, PowerPoint.", level="3", goal_code="CG1", outcome_group="Kiến thức"),
            CourseOutcome(course_version=version_1, sort_order=4, clo_code="CLO1.4", description="Vận dụng được kiến thức cơ bản về lập trình Python.", level="3", goal_code="CG1", outcome_group="Kiến thức"),
            CourseOutcome(course_version=version_1, sort_order=5, clo_code="CLO2.1", description="Tìm kiếm, thu thập, tổng hợp và giải quyết các vấn đề liên quan đến biểu diễn dữ liệu.", level="2", goal_code="CG2", outcome_group="Kĩ năng"),
            CourseOutcome(course_version=version_1, sort_order=6, clo_code="CLO2.2", description="Phối hợp giải quyết bài tập nhóm đúng tiến độ.", level="2", goal_code="CG2", outcome_group="Kĩ năng"),
            CourseOutcome(course_version=version_1, sort_order=7, clo_code="CLO2.3", description="Thành thạo việc sử dụng ứng dụng văn phòng và lập trình Python cơ bản.", level="3", goal_code="CG2", outcome_group="Kĩ năng"),
            CourseOutcome(course_version=version_1, sort_order=8, clo_code="CLO3.1", description="Hoàn thành các bài tập tại lớp và bài tập về nhà.", level="2", goal_code="CG3", outcome_group="Năng lực tự chủ tự chịu trách nhiệm"),
            CourseOutcome(course_version=version_1, sort_order=9, clo_code="CLO3.2", description="Tham gia thảo luận nhóm và bảo vệ ý kiến cá nhân.", level="2", goal_code="CG3", outcome_group="Năng lực tự chủ tự chịu trách nhiệm"),
            CourseOutcome(course_version=version_1, sort_order=10, clo_code="CLO3.3", description="Phối hợp với các thành viên để hoàn thành công việc.", level="2", goal_code="CG3", outcome_group="Năng lực tự chủ tự chịu trách nhiệm"),

            CourseAssessment(course_version=version_1, sort_order=1, assessment_type="Chuyên cần", content="Tham gia lớp seminar\nTham gia thảo luận, làm bài tập tại các buổi seminar", schedule="Tất cả các buổi seminar", weight=10, clos="1.x\n2.x\n3.x", assessment_tool="Phụ lục 2: rubric 1", assessment_criteria="", program_outcome=""),
            CourseAssessment(course_version=version_1, sort_order=2, assessment_type="Đánh giá quá trình", content="Bài kiểm tra cá nhân – 20% (Thực hành Word – Excel – Powerpoint)", schedule="Tuần 11", weight=40, clos="1.x\n2.x\n3.x", assessment_tool="Phụ lục 2: rubric 2", assessment_criteria="", program_outcome=""),
            CourseAssessment(course_version=version_1, sort_order=3, assessment_type="Đánh giá quá trình", content="Bài trắc nghiệm trên LMS - 20% (tổng hợp các kiến thức tất cả các chương)", schedule="Tuần 15", weight=None, clos="1.x\n2.x\n3.x", assessment_tool="Phụ lục 2: rubric 3", assessment_criteria="", program_outcome=""),
            CourseAssessment(course_version=version_1, sort_order=4, assessment_type="Đánh giá cuối kỳ", content="Toàn bộ nội dung học (trắc nghiệm khách quan trên máy)", schedule="Theo lịch của Trường", weight=50, clos="1.x\n2.x\n3.x", assessment_tool="Phụ lục 1: ma trận đề thi", assessment_criteria="", program_outcome=""),

            LessonPlan(course_version=version_1, sort_order=1, week_no=1, title="Tổng quan CNTT", content="Lịch sử và xu hướng phát triển", reading_material="Chương 1", teaching_activity="Giảng và thảo luận", assessment="Điểm danh", clos="CLO1.1"),
            LessonPlan(course_version=version_1, sort_order=2, week_no=2, title="Cấu trúc hệ thống máy tính", content="CPU, RAM, lưu trữ", reading_material="Chương 2", teaching_activity="Giảng và hỏi đáp", assessment="Quiz ngắn", clos="CLO2.1"),
        ]
    )

    db.session.commit()
    invalidate_course_search_index_cache()
