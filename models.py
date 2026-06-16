from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AiModelLibrary(Base):
    __tablename__ = "ai_model_library"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_name = Column(String)
    thumbnail_url = Column(String)
    skin_tone = Column(String, nullable=True)
    body_type = Column(String, nullable=True)
    age_range = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    style_tags = Column(String, nullable=True)
    pose_type = Column(String, nullable=True)
    category_fit = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AnalyticsEvents(Base):
    __tablename__ = "analytics_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    organization_id = Column(Integer, nullable=True)
    event_type = Column(String)
    entity_type = Column(String, nullable=True)
    entity_id = Column(Integer, nullable=True)
    event_metadata = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ApiKeys(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    key_name = Column(String)
    key_hash = Column(String)
    key_prefix = Column(String)
    last_used_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ApprovalWorkflows(Base):
    __tablename__ = "approval_workflows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    asset_id = Column(Integer)
    submitted_by_user_id = Column(Integer)
    reviewed_by_user_id = Column(Integer, nullable=True)
    status = Column(String)
    reviewer_notes = Column(String, nullable=True)
    submitted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AssetPerformanceMetrics(Base):
    __tablename__ = "asset_performance_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(Integer)
    storefront_connection_id = Column(Integer, nullable=True)
    metric_date = Column(String)
    views = Column(Integer)
    clicks = Column(Integer)
    conversions = Column(Integer)
    revenue = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AssetTags(Base):
    __tablename__ = "asset_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(Integer)
    tag_name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AssetVersions(Base):
    __tablename__ = "asset_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(Integer)
    version_number = Column(Integer)
    file_url = Column(String)
    thumbnail_url = Column(String, nullable=True)
    change_notes = Column(String, nullable=True)
    created_by_user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Assets(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    job_id = Column(Integer, nullable=True)
    uploader_user_id = Column(Integer, nullable=True)
    asset_type = Column(String)
    file_url = Column(String)
    thumbnail_url = Column(String, nullable=True)
    file_format = Column(String, nullable=True)
    resolution = Column(String, nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    is_deleted = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BatchJobItems(Base):
    __tablename__ = "batch_job_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    batch_job_id = Column(Integer)
    generation_job_id = Column(Integer, nullable=True)
    source_asset_id = Column(Integer)
    item_order = Column(Integer)
    status = Column(String)
    error_message = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BatchJobs(Base):
    __tablename__ = "batch_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    user_id = Column(Integer)
    job_type = Column(String)
    style_template_id = Column(Integer, nullable=True)
    total_items = Column(Integer)
    completed_items = Column(Integer)
    failed_items = Column(Integer)
    status = Column(String)
    total_credits_consumed = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BillingInvoices(Base):
    __tablename__ = "billing_invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    subscription_id = Column(Integer, nullable=True)
    amount = Column(Float)
    currency = Column(String)
    status = Column(String)
    payment_method = Column(String, nullable=True)
    external_invoice_id = Column(String, nullable=True)
    invoice_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    paid_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BrandKits(Base):
    __tablename__ = "brand_kits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    organization_id = Column(Integer, nullable=True)
    user_id = Column(Integer)
    name = Column(String)
    logo_url = Column(String, nullable=True)
    primary_color = Column(String, nullable=True)
    secondary_color = Column(String, nullable=True)
    accent_color = Column(String, nullable=True)
    font_heading = Column(String, nullable=True)
    font_body = Column(String, nullable=True)
    watermark_url = Column(String, nullable=True)
    watermark_opacity = Column(Float, nullable=True)
    tone_of_voice = Column(String, nullable=True)
    is_default = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CreditTransactions(Base):
    __tablename__ = "credit_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    subscription_id = Column(Integer, nullable=True)
    transaction_type = Column(String)
    credits_delta = Column(Integer)
    balance_after = Column(Integer)
    description = Column(String, nullable=True)
    related_job_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GenerationJobs(Base):
    __tablename__ = "generation_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    user_id = Column(Integer)
    job_type = Column(String)
    status = Column(String)
    generation_params = Column(String, nullable=True)
    credits_consumed = Column(Integer)
    error_message = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MusicTracks(Base):
    __tablename__ = "music_tracks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    artist = Column(String, nullable=True)
    genre = Column(String, nullable=True)
    mood = Column(String, nullable=True)
    duration_seconds = Column(Integer)
    file_url = Column(String)
    preview_url = Column(String, nullable=True)
    is_royalty_free = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    notification_type = Column(String)
    title = Column(String)
    message = Column(String)
    related_entity_type = Column(String, nullable=True)
    related_entity_id = Column(Integer, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OrganizationMembers(Base):
    __tablename__ = "organization_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    organization_id = Column(Integer)
    user_id = Column(Integer)
    role = Column(String)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Organizations(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    owner_user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Projects(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    organization_id = Column(Integer, nullable=True)
    name = Column(String)
    description = Column(String, nullable=True)
    product_category = Column(String, nullable=True)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StorefrontConnections(Base):
    __tablename__ = "storefront_connections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    organization_id = Column(Integer, nullable=True)
    platform = Column(String)
    store_name = Column(String, nullable=True)
    store_url = Column(String, nullable=True)
    access_token_hash = Column(String, nullable=True)
    is_active = Column(Integer)
    connected_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_synced_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StyleTemplates(Base):
    __tablename__ = "style_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    brand_kit_id = Column(Integer, nullable=True)
    user_id = Column(Integer)
    name = Column(String)
    template_type = Column(String)
    scene_preset = Column(String, nullable=True)
    background_prompt = Column(String, nullable=True)
    lighting_style = Column(String, nullable=True)
    aspect_ratio = Column(String, nullable=True)
    output_resolution = Column(String, nullable=True)
    template_params = Column(String, nullable=True)
    is_shared = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SubscriptionPlans(Base):
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_name = Column(String)
    monthly_credits = Column(Integer)
    price_monthly = Column(Float)
    price_yearly = Column(Float)
    max_team_members = Column(Integer)
    max_projects = Column(Integer)
    max_resolution = Column(String)
    bulk_generation = Column(Integer)
    video_generation = Column(Integer)
    brand_kits_limit = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subscriptions(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    plan = Column(String)
    credit_balance = Column(Integer)
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VideoProjects(Base):
    __tablename__ = "video_projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    user_id = Column(Integer)
    title = Column(String)
    video_template = Column(String, nullable=True)
    aspect_ratio = Column(String)
    duration_seconds = Column(Integer, nullable=True)
    music_track_id = Column(Integer, nullable=True)
    status = Column(String)
    output_asset_id = Column(Integer, nullable=True)
    platform_preset = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VideoScenes(Base):
    __tablename__ = "video_scenes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_project_id = Column(Integer)
    asset_id = Column(Integer)
    scene_order = Column(Integer)
    duration_ms = Column(Integer)
    transition_type = Column(String, nullable=True)
    text_overlay = Column(String, nullable=True)
    animation_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


