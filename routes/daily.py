from fastapi import APIRouter, Query, HTTPException
from models import (
    SleepRecordCreate, SleepRecordUpdate, SleepRecordResponse,
    DiaperRecordCreate, DiaperRecordUpdate, DiaperRecordResponse,
    CryRecordCreate, CryRecordUpdate, CryRecordResponse,
    FeedingRecordCreate, FeedingRecordUpdate, FeedingRecordResponse,
    GrowthRecordCreate, GrowthRecordUpdate, GrowthRecordResponse,
    ReminderRecordCreate, ReminderRecordUpdate, ReminderRecordResponse,
    TodaySummaryResponse,
)
from daily_records import sleep_service, diaper_service, cry_service, feeding_service, growth_service, reminder_service
from datetime import date, datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(tags=["日常记录"])


@router.post("/api/sleep", response_model=SleepRecordResponse, summary="创建睡眠记录", description="新增一条宝宝睡眠记录，记录入睡时间、睡眠类型、质量等信息")
async def create_sleep_record(data: SleepRecordCreate):
    try:
        return sleep_service.create(data.model_dump())
    except Exception as e:
        logger.error(f"创建睡眠记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/sleep", summary="获取睡眠记录列表", description="分页查询宝宝睡眠记录，支持按日期范围筛选")
async def list_sleep_records(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    page: int = Query(None, ge=1),
    page_size: int = Query(None, ge=1, le=200),
    start_date: str = Query(None),
    end_date: str = Query(None),
):
    try:
        return sleep_service.list_records(
            limit=limit, offset=offset, page=page, page_size=page_size,
            start_date=start_date, end_date=end_date
        )
    except Exception as e:
        logger.error(f"获取睡眠记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/sleep/ongoing", summary="获取进行中的睡眠", description="查询当前正在进行中的睡眠记录，用于判断宝宝是否正在睡觉")
async def get_ongoing_sleep():
    try:
        return sleep_service.get_ongoing()
    except Exception as e:
        logger.error(f"获取进行中睡眠失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/sleep/{record_id}", summary="获取睡眠记录详情", description="根据记录 ID 获取单条睡眠记录的完整信息")
async def get_sleep_record(record_id: str):
    record = sleep_service.get_by_id(record_id)
    if record:
        return record
    raise HTTPException(status_code=404, detail="睡眠记录不存在")


@router.put("/api/sleep/{record_id}", summary="更新睡眠记录", description="修改指定睡眠记录的内容，如结束时间、质量评分等")
async def update_sleep_record(record_id: str, data: SleepRecordUpdate):
    record = sleep_service.update(record_id, data.model_dump(exclude_none=True))
    if record:
        return record
    raise HTTPException(status_code=404, detail="睡眠记录不存在")


@router.delete("/api/sleep/{record_id}", summary="删除睡眠记录", description="根据记录 ID 删除指定的睡眠记录")
async def delete_sleep_record(record_id: str):
    if sleep_service.delete(record_id):
        return {"success": True, "message": "睡眠记录已删除"}
    raise HTTPException(status_code=404, detail="睡眠记录不存在")


# --- 排泄记录 ---
@router.post("/api/diaper", response_model=DiaperRecordResponse, summary="创建排泄记录", description="新增一条宝宝排泄（换尿布）记录，记录类型、颜色、质地等信息")
async def create_diaper_record(data: DiaperRecordCreate):
    try:
        return diaper_service.create(data.model_dump())
    except Exception as e:
        logger.error(f"创建排泄记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/diaper", summary="获取排泄记录列表", description="分页查询宝宝排泄记录，支持按日期范围筛选")
async def list_diaper_records(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    page: int = Query(None, ge=1),
    page_size: int = Query(None, ge=1, le=200),
    start_date: str = Query(None),
    end_date: str = Query(None),
):
    try:
        return diaper_service.list_records(
            limit=limit, offset=offset, page=page, page_size=page_size,
            start_date=start_date, end_date=end_date
        )
    except Exception as e:
        logger.error(f"获取排泄记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/diaper/{record_id}", summary="获取排泄记录详情", description="根据记录 ID 获取单条排泄记录的完整信息")
async def get_diaper_record(record_id: str):
    record = diaper_service.get_by_id(record_id)
    if record:
        return record
    raise HTTPException(status_code=404, detail="排泄记录不存在")


@router.put("/api/diaper/{record_id}", summary="更新排泄记录", description="修改指定排泄记录的内容")
async def update_diaper_record(record_id: str, data: DiaperRecordUpdate):
    record = diaper_service.update(record_id, data.model_dump(exclude_none=True))
    if record:
        return record
    raise HTTPException(status_code=404, detail="排泄记录不存在")


@router.delete("/api/diaper/{record_id}", summary="删除排泄记录", description="根据记录 ID 删除指定的排泄记录")
async def delete_diaper_record(record_id: str):
    if diaper_service.delete(record_id):
        return {"success": True, "message": "排泄记录已删除"}
    raise HTTPException(status_code=404, detail="排泄记录不存在")


# --- 哭声记录 ---
@router.get("/api/cry/analyze", summary="分析哭声原因", description="基于最近的哭声记录，智能分析宝宝可能哭闹的原因")
async def analyze_cry_reason():
    try:
        return cry_service.analyze_cry_reason()
    except Exception as e:
        logger.error(f"分析哭声原因失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/cry/ongoing", summary="获取进行中的哭闹", description="查询当前正在进行中的哭闹记录")
async def get_ongoing_cry():
    try:
        return cry_service.get_ongoing()
    except Exception as e:
        logger.error(f"获取进行中哭闹失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.post("/api/cry", response_model=CryRecordResponse, summary="创建哭声记录", description="新增一条宝宝哭声记录，记录开始/结束时间、原因、强度、安抚方式等")
async def create_cry_record(data: CryRecordCreate):
    try:
        return cry_service.create(data.model_dump())
    except Exception as e:
        logger.error(f"创建哭声记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/cry", summary="获取哭声记录列表", description="分页查询宝宝哭声记录，支持按日期范围筛选")
async def list_cry_records(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    page: int = Query(None, ge=1),
    page_size: int = Query(None, ge=1, le=200),
    start_date: str = Query(None),
    end_date: str = Query(None),
):
    try:
        return cry_service.list_records(
            limit=limit, offset=offset, page=page, page_size=page_size,
            start_date=start_date, end_date=end_date
        )
    except Exception as e:
        logger.error(f"获取哭声记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/cry/{record_id}", summary="获取哭声记录详情", description="根据记录 ID 获取单条哭声记录的完整信息")
async def get_cry_record(record_id: str):
    record = cry_service.get_by_id(record_id)
    if record:
        return record
    raise HTTPException(status_code=404, detail="哭声记录不存在")


@router.put("/api/cry/{record_id}", summary="更新哭声记录", description="修改指定哭声记录的内容")
async def update_cry_record(record_id: str, data: CryRecordUpdate):
    record = cry_service.update(record_id, data.model_dump(exclude_none=True))
    if record:
        return record
    raise HTTPException(status_code=404, detail="哭声记录不存在")


@router.delete("/api/cry/{record_id}", summary="删除哭声记录", description="根据记录 ID 删除指定的哭声记录")
async def delete_cry_record(record_id: str):
    if cry_service.delete(record_id):
        return {"success": True, "message": "哭声记录已删除"}
    raise HTTPException(status_code=404, detail="哭声记录不存在")


# --- 喂养记录 ---
@router.post("/api/feeding", response_model=FeedingRecordResponse, summary="创建喂养记录", description="新增一条宝宝喂养记录，记录喂养类型、奶量、时长、辅食等信息")
async def create_feeding_record(data: FeedingRecordCreate):
    try:
        return feeding_service.create(data.model_dump())
    except Exception as e:
        logger.error(f"创建喂养记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/feeding", summary="获取喂养记录列表", description="分页查询宝宝喂养记录，支持按日期范围筛选")
async def list_feeding_records(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    page: int = Query(None, ge=1),
    page_size: int = Query(None, ge=1, le=200),
    start_date: str = Query(None),
    end_date: str = Query(None),
):
    try:
        return feeding_service.list_records(
            limit=limit, offset=offset, page=page, page_size=page_size,
            start_date=start_date, end_date=end_date
        )
    except Exception as e:
        logger.error(f"获取喂养记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/feeding/{record_id}", summary="获取喂养记录详情", description="根据记录 ID 获取单条喂养记录的完整信息")
async def get_feeding_record(record_id: str):
    record = feeding_service.get_by_id(record_id)
    if record:
        return record
    raise HTTPException(status_code=404, detail="喂养记录不存在")


@router.put("/api/feeding/{record_id}", summary="更新喂养记录", description="修改指定喂养记录的内容")
async def update_feeding_record(record_id: str, data: FeedingRecordUpdate):
    record = feeding_service.update(record_id, data.model_dump(exclude_none=True))
    if record:
        return record
    raise HTTPException(status_code=404, detail="喂养记录不存在")


@router.delete("/api/feeding/{record_id}", summary="删除喂养记录", description="根据记录 ID 删除指定的喂养记录")
async def delete_feeding_record(record_id: str):
    if feeding_service.delete(record_id):
        return {"success": True, "message": "喂养记录已删除"}
    raise HTTPException(status_code=404, detail="喂养记录不存在")


# --- 生长发育记录 ---
@router.post("/api/growth", response_model=GrowthRecordResponse, summary="创建生长发育记录", description="新增一条宝宝生长发育记录，记录体重、身高、头围、体温等指标")
async def create_growth_record(data: GrowthRecordCreate):
    try:
        return growth_service.create(data.model_dump())
    except Exception as e:
        logger.error(f"创建生长发育记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/growth", summary="获取生长发育记录列表", description="分页查询宝宝生长发育记录，支持按日期范围筛选")
async def list_growth_records(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    page: int = Query(None, ge=1),
    page_size: int = Query(None, ge=1, le=200),
    start_date: str = Query(None),
    end_date: str = Query(None),
):
    try:
        return growth_service.list_records(
            limit=limit, offset=offset, page=page, page_size=page_size,
            start_date=start_date, end_date=end_date
        )
    except Exception as e:
        logger.error(f"获取生长发育记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/growth/latest", summary="获取最新生长发育记录", description="获取最近一条生长发育记录，用于展示宝宝最新体测数据")
async def get_latest_growth_record():
    record = growth_service.get_latest()
    if record:
        return {"success": True, "record": record}
    return {"success": False, "message": "暂无生长发育记录"}


@router.get("/api/growth/{record_id}", summary="获取生长发育记录详情", description="根据记录 ID 获取单条生长发育记录的完整信息")
async def get_growth_record(record_id: str):
    record = growth_service.get_by_id(record_id)
    if record:
        return record
    raise HTTPException(status_code=404, detail="生长发育记录不存在")


@router.put("/api/growth/{record_id}", summary="更新生长发育记录", description="修改指定生长发育记录的内容")
async def update_growth_record(record_id: str, data: GrowthRecordUpdate):
    record = growth_service.update(record_id, data.model_dump(exclude_none=True))
    if record:
        return record
    raise HTTPException(status_code=404, detail="生长发育记录不存在")


@router.delete("/api/growth/{record_id}", summary="删除生长发育记录", description="根据记录 ID 删除指定的生长发育记录")
async def delete_growth_record(record_id: str):
    if growth_service.delete(record_id):
        return {"success": True, "message": "生长发育记录已删除"}
    raise HTTPException(status_code=404, detail="生长发育记录不存在")


# --- 提醒记录 ---
@router.post("/api/reminder", response_model=ReminderRecordResponse, summary="创建提醒记录", description="新增一条提醒记录，用于设置疫苗接种、体检、喂药等提醒")
async def create_reminder_record(data: ReminderRecordCreate):
    try:
        return reminder_service.create(data.model_dump())
    except Exception as e:
        logger.error(f"创建提醒记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/reminder", summary="获取提醒记录列表", description="分页查询提醒记录，支持按状态筛选")
async def list_reminder_records(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    page: int = Query(None, ge=1),
    page_size: int = Query(None, ge=1, le=200),
    status: str = Query(None),
):
    try:
        return reminder_service.list_records(
            limit=limit, offset=offset, page=page, page_size=page_size
        )
    except Exception as e:
        logger.error(f"获取提醒记录失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")


@router.get("/api/reminder/pending", summary="获取待处理提醒", description="获取所有状态为待处理的提醒记录列表")
async def get_pending_reminders():
    records = reminder_service.get_pending()
    return {"success": True, "records": records, "total": len(records)}


@router.get("/api/reminder/today", summary="获取今日提醒", description="获取今天需要处理的提醒记录列表")
async def get_today_reminders():
    records = reminder_service.get_today_reminders()
    return {"success": True, "records": records, "total": len(records)}


@router.get("/api/reminder/{record_id}", summary="获取提醒记录详情", description="根据记录 ID 获取单条提醒记录的完整信息")
async def get_reminder_record(record_id: str):
    record = reminder_service.get_by_id(record_id)
    if record:
        return record
    raise HTTPException(status_code=404, detail="提醒记录不存在")


@router.put("/api/reminder/{record_id}", summary="更新提醒记录", description="修改指定提醒记录的内容，如状态、时间等")
async def update_reminder_record(record_id: str, data: ReminderRecordUpdate):
    record = reminder_service.update(record_id, data.model_dump(exclude_none=True))
    if record:
        return record
    raise HTTPException(status_code=404, detail="提醒记录不存在")


@router.delete("/api/reminder/{record_id}", summary="删除提醒记录", description="根据记录 ID 删除指定的提醒记录")
async def delete_reminder_record(record_id: str):
    if reminder_service.delete(record_id):
        return {"success": True, "message": "提醒记录已删除"}
    raise HTTPException(status_code=404, detail="提醒记录不存在")


# --- 今日汇总 ---
@router.get("/api/today/summary", response_model=TodaySummaryResponse, summary="获取今日汇总", description="汇总今日宝宝的睡眠、排泄、哭闹、喂养等各项数据，并生成智能洞察建议")
async def get_today_summary():
    try:
        today = date.today().isoformat()

        sleep_records = sleep_service.get_today_records()
        total_minutes = 0
        nap_count = 0
        nap_minutes = 0
        night_minutes = 0
        is_ongoing = False

        for r in sleep_records:
            if r.get("is_ongoing"):
                is_ongoing = True
                start = datetime.strptime(r["start_time"], "%Y-%m-%d %H:%M")
                diff = int((datetime.now() - start).total_seconds() / 60)
                total_minutes += diff
            else:
                duration = r.get("duration_minutes", 0)
                total_minutes += duration
                
                time_str = r.get("start_time", "")
                if time_str:
                    hour = int(time_str.split()[1].split(":")[0])
                    if 6 <= hour < 18:
                        nap_count += 1
                        nap_minutes += duration
                    else:
                        night_minutes += duration

        diaper_records = diaper_service.get_today_records()
        diaper_count = len(diaper_records)
        last_diaper = None
        abnormal_color = False
        pee_count = 0
        poop_count = 0
        colors: list = []

        if diaper_records:
            diaper_records.sort(key=lambda x: x.get("time", ""), reverse=True)
            last_diaper = diaper_records[0]
            color = last_diaper.get("poop_color") or last_diaper.get("color")
            abnormal_color = color in ["red", "black", "white"]
            for r in diaper_records:
                dt = r.get("diaper_type", "")
                if dt in ("pee", "pee_only", "小便", "尿"):
                    pee_count += 1
                elif dt in ("poop", "poop_only", "大便", "便"):
                    poop_count += 1
                elif dt in ("both", "pee_poop", "大小便"):
                    pee_count += 1
                    poop_count += 1
                else:
                    poop_color = r.get("poop_color") or r.get("color")
                    if poop_color and poop_color not in colors:
                        colors.append(poop_color)

        cry_records = cry_service.get_today_records()
        cry_count = len(cry_records)
        last_cry = None
        cry_total_minutes = 0
        cry_is_ongoing = False
        cry_top_reason = None
        reason_counts: dict = {}

        if cry_records:
            cry_records.sort(key=lambda x: x.get("start_time", ""), reverse=True)
            last_cry = cry_records[0]
            for r in cry_records:
                if r.get("is_ongoing"):
                    cry_is_ongoing = True
                    start = datetime.strptime(r["start_time"], "%Y-%m-%d %H:%M")
                    cry_total_minutes += max(0, int((datetime.now() - start).total_seconds() / 60))
                else:
                    cry_total_minutes += r.get("duration_minutes", 0)
                reason = r.get("reason", "")
                if reason:
                    reason_counts[reason] = reason_counts.get(reason, 0) + 1
            if reason_counts:
                cry_top_reason = max(reason_counts, key=reason_counts.get)

        feeding_records = feeding_service.get_today_records()
        feeding_count = len(feeding_records)
        total_milk_volume = sum(r.get("amount_ml", 0) or r.get("milk_volume", 0) or 0 for r in feeding_records)

        hours = total_minutes // 60
        mins = total_minutes % 60
        total_display = f"{hours}小时{mins}分钟" if hours > 0 else f"{mins}分钟"

        insights: list = []
        if is_ongoing:
            insights.append("宝宝正在睡觉中，请保持安静环境。")
        if cry_is_ongoing:
            if cry_top_reason:
                insights.append(f"宝宝正在哭闹，可能原因是：{cry_top_reason}，请及时安抚。")
            else:
                insights.append("宝宝正在哭闹中，请及时查看原因。")
        if abnormal_color:
            insights.append("⚠️ 检测到异常便便颜色，请密切关注并咨询医生。")
        if total_milk_volume > 0 and total_milk_volume < 300:
            insights.append(f"今日总奶量 {total_milk_volume}ml，偏低，请注意观察宝宝进食情况。")
        elif total_milk_volume > 0 and total_milk_volume > 1000:
            insights.append(f"今日总奶量 {total_milk_volume}ml，偏高，请注意控制适量。")

        return {
            "success": True,
            "date": today,
            "sleep": {
                "total_minutes": total_minutes,
                "total_display": total_display,
                "nap_count": nap_count,
                "nap_minutes": nap_minutes,
                "night_minutes": night_minutes,
                "is_ongoing": is_ongoing,
                "records": sleep_records
            },
            "diaper": {
                "total_count": diaper_count,
                "count": diaper_count,
                "pee_count": pee_count,
                "poop_count": poop_count,
                "colors": colors,
                "has_abnormal": abnormal_color,
                "abnormal_color": abnormal_color,
                "last_diaper": last_diaper,
                "records": diaper_records
            },
            "cry": {
                "total_count": cry_count,
                "count": cry_count,
                "total_minutes": cry_total_minutes,
                "is_ongoing": cry_is_ongoing,
                "top_reason": cry_top_reason,
                "last_cry": last_cry,
                "records": cry_records
            },
            "feeding": {
                "count": feeding_count,
                "total_milk_volume": total_milk_volume,
                "records": feeding_records
            },
            "insights": insights
        }
    except Exception as e:
        logger.error(f"获取今日汇总失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务内部错误，请稍后重试")
