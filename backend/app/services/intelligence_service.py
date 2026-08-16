import json
from datetime import datetime, timezone
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from backend.app.models.models import ActivityEvent, LiveBrowserState, BrowserSession
from backend.app.schemas.schemas import TabIntelligenceItem, LiveFeedItem, BrowserStateResponse, BrowserStateCreate


class IntelligenceService:

    def update_browser_state(self, db: Session, payload: BrowserStateCreate) -> LiveBrowserState:
        state = db.query(LiveBrowserState).first()
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        if not state:
            state = LiveBrowserState(
                total_open_tabs=payload.total_open_tabs,
                background_tabs_count=payload.background_tabs_count,
                window_count=payload.window_count,
                active_tab_domain=payload.active_tab_domain,
                active_tab_title=payload.active_tab_title,
                active_tab_url=payload.active_tab_url,
                active_tab_start_time=now,
                last_activity_timestamp=now,
                currently_open_domains=json.dumps(payload.currently_open_domains),
                open_tabs_detail_json=json.dumps(payload.open_tabs_detail)
            )
            db.add(state)
        else:
            if state.active_tab_domain != payload.active_tab_domain:
                state.active_tab_start_time = now

            state.total_open_tabs = payload.total_open_tabs
            state.background_tabs_count = payload.background_tabs_count
            state.window_count = payload.window_count
            state.active_tab_domain = payload.active_tab_domain
            state.active_tab_title = payload.active_tab_title
            state.active_tab_url = payload.active_tab_url
            state.last_activity_timestamp = now
            state.currently_open_domains = json.dumps(payload.currently_open_domains)
            state.open_tabs_detail_json = json.dumps(payload.open_tabs_detail)

        db.commit()
        db.refresh(state)
        return state

    def get_browser_state(self, db: Session) -> BrowserStateResponse:
        state = db.query(LiveBrowserState).first()
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        if not state:
            return BrowserStateResponse(
                total_open_tabs=0,
                background_tabs_count=0,
                window_count=0,
                active_tab_domain="None",
                active_tab_title="No Active Tab",
                active_tab_url="",
                time_spent_current_tab_seconds=0,
                time_spent_formatted="0s",
                last_activity_timestamp=now,
                currently_open_domains=[],
                open_tabs_detail=[]
            )

        start_time = state.active_tab_start_time or state.updated_at or now
        time_spent_sec = int((now - start_time).total_seconds())
        time_spent_sec = max(0, time_spent_sec)

        mins = time_spent_sec // 60
        secs = time_spent_sec % 60
        hrs = mins // 60
        if hrs > 0:
            formatted_time = f"{hrs}h {mins % 60}m"
        elif mins > 0:
            formatted_time = f"{mins}m {secs}s"
        else:
            formatted_time = f"{secs}s"

        open_domains = json.loads(state.currently_open_domains) if state.currently_open_domains else []
        open_tabs_list = json.loads(state.open_tabs_detail_json) if hasattr(state, 'open_tabs_detail_json') and state.open_tabs_detail_json else []

        return BrowserStateResponse(
            total_open_tabs=state.total_open_tabs,
            background_tabs_count=state.background_tabs_count,
            window_count=state.window_count,
            active_tab_domain=state.active_tab_domain or "None",
            active_tab_title=state.active_tab_title or "No Active Tab",
            active_tab_url=state.active_tab_url or "",
            time_spent_current_tab_seconds=time_spent_sec,
            time_spent_formatted=formatted_time,
            last_activity_timestamp=state.last_activity_timestamp or now,
            currently_open_domains=open_domains,
            open_tabs_detail=open_tabs_list
        )

    def get_tab_history_intelligence(self, db: Session) -> List[TabIntelligenceItem]:
        activities = db.query(ActivityEvent).all()
        if not activities:
            return []

        # Get current live open domains
        state = db.query(LiveBrowserState).first()
        open_domains = json.loads(state.currently_open_domains) if (state and state.currently_open_domains) else []

        # Group by domain
        domain_groups: Dict[str, List[ActivityEvent]] = {}
        for act in activities:
            d = act.domain or "unknown"
            if d not in domain_groups:
                domain_groups[d] = []
            domain_groups[d].append(act)

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        results = []

        for domain, events in domain_groups.items():
            times_opened = len(events)
            total_duration = sum(e.duration_seconds for e in events)

            # Session count & avg duration
            session_ids = set(e.session_id for e in events if e.session_id is not None)
            session_count = max(len(session_ids), 1)
            avg_session_sec = total_duration // session_count

            timestamps = [e.timestamp for e in events if e.timestamp]
            timestamps.sort()

            first_opened_str = timestamps[0].strftime("%b %d, %H:%M") if timestamps else "N/A"
            last_opened_str = timestamps[-1].strftime("%b %d, %H:%M") if timestamps else "N/A"

            # Last active ago calculation
            last_active = timestamps[-1] if timestamps else now
            sec_ago = int((now - last_active).total_seconds())
            if sec_ago < 60:
                last_active_ago = f"{sec_ago}s ago"
            elif sec_ago < 3600:
                last_active_ago = f"{sec_ago // 60}m ago"
            else:
                last_active_ago = f"{sec_ago // 3600}h ago"

            # Format total duration
            t_mins = total_duration // 60
            t_hrs = t_mins // 60
            if t_hrs > 0:
                t_fmt = f"{t_hrs}h {t_mins % 60}m"
            else:
                t_fmt = f"{t_mins}m {total_duration % 60}s"

            # Format avg session duration
            a_mins = avg_session_sec // 60
            a_hrs = a_mins // 60
            if a_hrs > 0:
                a_fmt = f"{a_hrs}h {a_mins % 60}m"
            else:
                a_fmt = f"{a_mins}m {avg_session_sec % 60}s"

            # Primary category
            categories = [e.category.value if hasattr(e.category, 'value') else str(e.category) for e in events]
            top_cat = max(set(categories), key=categories.count) if categories else "General"

            is_open = domain in open_domains or (state and state.active_tab_domain == domain)

            results.append(TabIntelligenceItem(
                domain=domain,
                times_opened=times_opened,
                total_duration_seconds=total_duration,
                total_duration_formatted=t_fmt,
                session_count=session_count,
                avg_session_duration_seconds=avg_session_sec,
                avg_session_duration_formatted=a_fmt,
                first_opened=first_opened_str,
                last_opened=last_opened_str,
                last_active_ago=last_active_ago,
                is_currently_open=is_open,
                category=top_cat
            ))

        # Sort by total duration descending by default
        results.sort(key=lambda x: x.total_duration_seconds, reverse=True)
        return results

    def get_live_activity_feed(self, db: Session, limit: int = 20) -> List[LiveFeedItem]:
        activities = db.query(ActivityEvent).order_by(ActivityEvent.timestamp.desc()).limit(limit).all()
        feed_items = []

        for a in activities:
            dur = a.duration_seconds
            mins = dur // 60
            secs = dur % 60
            dur_fmt = f"{mins}m {secs}s" if mins > 0 else f"{secs}s"

            time_str = a.timestamp.strftime("%H:%M:%S") if a.timestamp else "Just now"

            cat_val = a.category.value if hasattr(a.category, 'value') else str(a.category)

            feed_items.append(LiveFeedItem(
                id=a.id,
                timestamp_str=time_str,
                domain=a.domain,
                title=a.title or a.domain,
                category=cat_val,
                activity_type=a.activity_type or "Browsing",
                duration_formatted=dur_fmt,
                ai_summary=a.ai_summary
            ))

        return feed_items


intelligence_service = IntelligenceService()
