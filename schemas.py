from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AiModelLibrary(BaseModel):
    model_name: str
    thumbnail_url: str
    skin_tone: Optional[str]=None
    body_type: Optional[str]=None
    age_range: Optional[str]=None
    gender: Optional[str]=None
    style_tags: Optional[str]=None
    pose_type: Optional[str]=None
    category_fit: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadAiModelLibrary(BaseModel):
    model_name: str
    thumbnail_url: str
    skin_tone: Optional[str]=None
    body_type: Optional[str]=None
    age_range: Optional[str]=None
    gender: Optional[str]=None
    style_tags: Optional[str]=None
    pose_type: Optional[str]=None
    category_fit: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AnalyticsEvents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    organization_id: Optional[Union[int, float]]=None
    event_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    event_metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAnalyticsEvents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    organization_id: Optional[Union[int, float]]=None
    event_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    event_metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ApiKeys(BaseModel):
    user_id: int
    key_name: str
    key_hash: str
    key_prefix: str
    last_used_at_dt: Optional[Any]=None
    expires_at_dt: Optional[Any]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadApiKeys(BaseModel):
    user_id: int
    key_name: str
    key_hash: str
    key_prefix: str
    last_used_at_dt: Optional[Any]=None
    expires_at_dt: Optional[Any]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ApprovalWorkflows(BaseModel):
    project_id: int
    asset_id: int
    submitted_by_user_id: int
    reviewed_by_user_id: Optional[Union[int, float]]=None
    status: str
    reviewer_notes: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None


class ReadApprovalWorkflows(BaseModel):
    project_id: int
    asset_id: int
    submitted_by_user_id: int
    reviewed_by_user_id: Optional[Union[int, float]]=None
    status: str
    reviewer_notes: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AssetPerformanceMetrics(BaseModel):
    asset_id: int
    storefront_connection_id: Optional[Union[int, float]]=None
    metric_date: str
    views: int
    clicks: int
    conversions: int
    revenue: float
    created_at_dt: Optional[Any]=None


class ReadAssetPerformanceMetrics(BaseModel):
    asset_id: int
    storefront_connection_id: Optional[Union[int, float]]=None
    metric_date: str
    views: int
    clicks: int
    conversions: int
    revenue: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AssetTags(BaseModel):
    asset_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None


class ReadAssetTags(BaseModel):
    asset_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AssetVersions(BaseModel):
    asset_id: int
    version_number: int
    file_url: str
    thumbnail_url: Optional[str]=None
    change_notes: Optional[str]=None
    created_by_user_id: int
    created_at_dt: Optional[Any]=None


class ReadAssetVersions(BaseModel):
    asset_id: int
    version_number: int
    file_url: str
    thumbnail_url: Optional[str]=None
    change_notes: Optional[str]=None
    created_by_user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Assets(BaseModel):
    project_id: int
    job_id: Optional[Union[int, float]]=None
    uploader_user_id: Optional[Union[int, float]]=None
    asset_type: str
    file_url: str
    thumbnail_url: Optional[str]=None
    file_format: Optional[str]=None
    resolution: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    is_deleted: int
    created_at_dt: Optional[Any]=None


class ReadAssets(BaseModel):
    project_id: int
    job_id: Optional[Union[int, float]]=None
    uploader_user_id: Optional[Union[int, float]]=None
    asset_type: str
    file_url: str
    thumbnail_url: Optional[str]=None
    file_format: Optional[str]=None
    resolution: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    is_deleted: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BatchJobItems(BaseModel):
    batch_job_id: int
    generation_job_id: Optional[Union[int, float]]=None
    source_asset_id: int
    item_order: int
    status: str
    error_message: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBatchJobItems(BaseModel):
    batch_job_id: int
    generation_job_id: Optional[Union[int, float]]=None
    source_asset_id: int
    item_order: int
    status: str
    error_message: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BatchJobs(BaseModel):
    project_id: int
    user_id: int
    job_type: str
    style_template_id: Optional[Union[int, float]]=None
    total_items: int
    completed_items: int
    failed_items: int
    status: str
    total_credits_consumed: int
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadBatchJobs(BaseModel):
    project_id: int
    user_id: int
    job_type: str
    style_template_id: Optional[Union[int, float]]=None
    total_items: int
    completed_items: int
    failed_items: int
    status: str
    total_credits_consumed: int
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BillingInvoices(BaseModel):
    user_id: int
    subscription_id: Optional[Union[int, float]]=None
    amount: float
    currency: str
    status: str
    payment_method: Optional[str]=None
    external_invoice_id: Optional[str]=None
    invoice_date_dt: Optional[Any]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadBillingInvoices(BaseModel):
    user_id: int
    subscription_id: Optional[Union[int, float]]=None
    amount: float
    currency: str
    status: str
    payment_method: Optional[str]=None
    external_invoice_id: Optional[str]=None
    invoice_date_dt: Optional[Any]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BrandKits(BaseModel):
    organization_id: Optional[Union[int, float]]=None
    user_id: int
    name: str
    logo_url: Optional[str]=None
    primary_color: Optional[str]=None
    secondary_color: Optional[str]=None
    accent_color: Optional[str]=None
    font_heading: Optional[str]=None
    font_body: Optional[str]=None
    watermark_url: Optional[str]=None
    watermark_opacity: Optional[float]=None
    tone_of_voice: Optional[str]=None
    is_default: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBrandKits(BaseModel):
    organization_id: Optional[Union[int, float]]=None
    user_id: int
    name: str
    logo_url: Optional[str]=None
    primary_color: Optional[str]=None
    secondary_color: Optional[str]=None
    accent_color: Optional[str]=None
    font_heading: Optional[str]=None
    font_body: Optional[str]=None
    watermark_url: Optional[str]=None
    watermark_opacity: Optional[float]=None
    tone_of_voice: Optional[str]=None
    is_default: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CreditTransactions(BaseModel):
    user_id: int
    subscription_id: Optional[Union[int, float]]=None
    transaction_type: str
    credits_delta: int
    balance_after: int
    description: Optional[str]=None
    related_job_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCreditTransactions(BaseModel):
    user_id: int
    subscription_id: Optional[Union[int, float]]=None
    transaction_type: str
    credits_delta: int
    balance_after: int
    description: Optional[str]=None
    related_job_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GenerationJobs(BaseModel):
    project_id: int
    user_id: int
    job_type: str
    status: str
    generation_params: Optional[str]=None
    credits_consumed: int
    error_message: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadGenerationJobs(BaseModel):
    project_id: int
    user_id: int
    job_type: str
    status: str
    generation_params: Optional[str]=None
    credits_consumed: int
    error_message: Optional[str]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MusicTracks(BaseModel):
    title: str
    artist: Optional[str]=None
    genre: Optional[str]=None
    mood: Optional[str]=None
    duration_seconds: int
    file_url: str
    preview_url: Optional[str]=None
    is_royalty_free: int
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadMusicTracks(BaseModel):
    title: str
    artist: Optional[str]=None
    genre: Optional[str]=None
    mood: Optional[str]=None
    duration_seconds: int
    file_url: str
    preview_url: Optional[str]=None
    is_royalty_free: int
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    message: str
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    message: str
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrganizationMembers(BaseModel):
    organization_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None


class ReadOrganizationMembers(BaseModel):
    organization_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Organizations(BaseModel):
    name: str
    owner_user_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOrganizations(BaseModel):
    name: str
    owner_user_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Projects(BaseModel):
    user_id: int
    organization_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    product_category: Optional[str]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProjects(BaseModel):
    user_id: int
    organization_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    product_category: Optional[str]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StorefrontConnections(BaseModel):
    user_id: int
    organization_id: Optional[Union[int, float]]=None
    platform: str
    store_name: Optional[str]=None
    store_url: Optional[str]=None
    access_token_hash: Optional[str]=None
    is_active: int
    connected_at_dt: Optional[Any]=None
    last_synced_at_dt: Optional[Any]=None


class ReadStorefrontConnections(BaseModel):
    user_id: int
    organization_id: Optional[Union[int, float]]=None
    platform: str
    store_name: Optional[str]=None
    store_url: Optional[str]=None
    access_token_hash: Optional[str]=None
    is_active: int
    connected_at_dt: Optional[Any]=None
    last_synced_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StyleTemplates(BaseModel):
    brand_kit_id: Optional[Union[int, float]]=None
    user_id: int
    name: str
    template_type: str
    scene_preset: Optional[str]=None
    background_prompt: Optional[str]=None
    lighting_style: Optional[str]=None
    aspect_ratio: Optional[str]=None
    output_resolution: Optional[str]=None
    template_params: Optional[str]=None
    is_shared: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStyleTemplates(BaseModel):
    brand_kit_id: Optional[Union[int, float]]=None
    user_id: int
    name: str
    template_type: str
    scene_preset: Optional[str]=None
    background_prompt: Optional[str]=None
    lighting_style: Optional[str]=None
    aspect_ratio: Optional[str]=None
    output_resolution: Optional[str]=None
    template_params: Optional[str]=None
    is_shared: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SubscriptionPlans(BaseModel):
    plan_name: str
    monthly_credits: int
    price_monthly: float
    price_yearly: float
    max_team_members: int
    max_projects: int
    max_resolution: str
    bulk_generation: int
    video_generation: int
    brand_kits_limit: int
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadSubscriptionPlans(BaseModel):
    plan_name: str
    monthly_credits: int
    price_monthly: float
    price_yearly: float
    max_team_members: int
    max_projects: int
    max_resolution: str
    bulk_generation: int
    video_generation: int
    brand_kits_limit: int
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subscriptions(BaseModel):
    user_id: int
    plan: str
    credit_balance: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSubscriptions(BaseModel):
    user_id: int
    plan: str
    credit_balance: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class VideoProjects(BaseModel):
    project_id: int
    user_id: int
    title: str
    video_template: Optional[str]=None
    aspect_ratio: str
    duration_seconds: Optional[Union[int, float]]=None
    music_track_id: Optional[Union[int, float]]=None
    status: str
    output_asset_id: Optional[Union[int, float]]=None
    platform_preset: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVideoProjects(BaseModel):
    project_id: int
    user_id: int
    title: str
    video_template: Optional[str]=None
    aspect_ratio: str
    duration_seconds: Optional[Union[int, float]]=None
    music_track_id: Optional[Union[int, float]]=None
    status: str
    output_asset_id: Optional[Union[int, float]]=None
    platform_preset: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class VideoScenes(BaseModel):
    video_project_id: int
    asset_id: int
    scene_order: int
    duration_ms: int
    transition_type: Optional[str]=None
    text_overlay: Optional[str]=None
    animation_type: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadVideoScenes(BaseModel):
    video_project_id: int
    asset_id: int
    scene_order: int
    duration_ms: int
    transition_type: Optional[str]=None
    text_overlay: Optional[str]=None
    animation_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAnalyticsEvents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    organization_id: Optional[Union[int, float]]=None
    event_type: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    event_metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMusicTracks(BaseModel):
    title: str = Field(..., max_length=255)
    artist: Optional[str]=None
    genre: Optional[str]=None
    mood: Optional[str]=None
    duration_seconds: Union[int, float] = Field(...)
    file_url: str = Field(..., max_length=100)
    preview_url: Optional[str]=None
    is_royalty_free: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCreditTransactions(BaseModel):
    user_id: Union[int, float] = Field(...)
    subscription_id: Optional[Union[int, float]]=None
    transaction_type: str = Field(..., max_length=30)
    credits_delta: Union[int, float] = Field(...)
    balance_after: Union[int, float] = Field(...)
    description: Optional[str]=None
    related_job_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMusicTracksId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    artist: Optional[str]=None
    genre: Optional[str]=None
    mood: Optional[str]=None
    duration_seconds: Union[int, float] = Field(...)
    file_url: str = Field(..., max_length=100)
    preview_url: Optional[str]=None
    is_royalty_free: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCreditTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    subscription_id: Optional[Union[int, float]]=None
    transaction_type: str = Field(..., max_length=30)
    credits_delta: Union[int, float] = Field(...)
    balance_after: Union[int, float] = Field(...)
    description: Optional[str]=None
    related_job_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostApiKeys(BaseModel):
    user_id: Union[int, float] = Field(...)
    key_name: str = Field(..., max_length=100)
    key_hash: str = Field(..., max_length=255)
    key_prefix: str = Field(..., max_length=10)
    last_used_at_dt: Optional[str]=None
    expires_at_dt: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutApiKeysId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    key_name: str = Field(..., max_length=100)
    key_hash: str = Field(..., max_length=255)
    key_prefix: str = Field(..., max_length=10)
    last_used_at_dt: Optional[str]=None
    expires_at_dt: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssets(BaseModel):
    project_id: Union[int, float] = Field(...)
    job_id: Optional[Union[int, float]]=None
    uploader_user_id: Optional[Union[int, float]]=None
    asset_type: str = Field(..., max_length=30)
    file_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    file_format: Optional[str]=None
    resolution: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssetsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    job_id: Optional[Union[int, float]]=None
    uploader_user_id: Optional[Union[int, float]]=None
    asset_type: str = Field(..., max_length=30)
    file_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    file_format: Optional[str]=None
    resolution: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    is_deleted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAnalyticsEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    organization_id: Optional[Union[int, float]]=None
    event_type: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    event_metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssetVersions(BaseModel):
    asset_id: Union[int, float] = Field(...)
    version_number: Union[int, float] = Field(...)
    file_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    change_notes: Optional[str]=None
    created_by_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssetVersionsId(BaseModel):
    id: str = Field(..., max_length=100)
    asset_id: Union[int, float] = Field(...)
    version_number: Union[int, float] = Field(...)
    file_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    change_notes: Optional[str]=None
    created_by_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiModelLibrary(BaseModel):
    model_name: str = Field(..., max_length=255)
    thumbnail_url: str = Field(..., max_length=100)
    skin_tone: Optional[str]=None
    body_type: Optional[str]=None
    age_range: Optional[str]=None
    gender: Optional[str]=None
    style_tags: Optional[str]=None
    pose_type: Optional[str]=None
    category_fit: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiModelLibraryId(BaseModel):
    id: str = Field(..., max_length=100)
    model_name: str = Field(..., max_length=255)
    thumbnail_url: str = Field(..., max_length=100)
    skin_tone: Optional[str]=None
    body_type: Optional[str]=None
    age_range: Optional[str]=None
    gender: Optional[str]=None
    style_tags: Optional[str]=None
    pose_type: Optional[str]=None
    category_fit: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssetTags(BaseModel):
    asset_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssetTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    asset_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGenerationJobs(BaseModel):
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    job_type: str = Field(..., max_length=30)
    status: str = Field(..., max_length=20)
    generation_params: Optional[str]=None
    credits_consumed: Union[int, float] = Field(...)
    error_message: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGenerationJobsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    job_type: str = Field(..., max_length=30)
    status: str = Field(..., max_length=20)
    generation_params: Optional[str]=None
    credits_consumed: Union[int, float] = Field(...)
    error_message: Optional[str]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostApprovalWorkflows(BaseModel):
    project_id: Union[int, float] = Field(...)
    asset_id: Union[int, float] = Field(...)
    submitted_by_user_id: Union[int, float] = Field(...)
    reviewed_by_user_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    reviewer_notes: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutApprovalWorkflowsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    asset_id: Union[int, float] = Field(...)
    submitted_by_user_id: Union[int, float] = Field(...)
    reviewed_by_user_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    reviewer_notes: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBatchJobItems(BaseModel):
    batch_job_id: Union[int, float] = Field(...)
    generation_job_id: Optional[Union[int, float]]=None
    source_asset_id: Union[int, float] = Field(...)
    item_order: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    error_message: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBatchJobItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    batch_job_id: Union[int, float] = Field(...)
    generation_job_id: Optional[Union[int, float]]=None
    source_asset_id: Union[int, float] = Field(...)
    item_order: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    error_message: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBrandKits(BaseModel):
    organization_id: Optional[Union[int, float]]=None
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    logo_url: Optional[str]=None
    primary_color: Optional[str]=None
    secondary_color: Optional[str]=None
    accent_color: Optional[str]=None
    font_heading: Optional[str]=None
    font_body: Optional[str]=None
    watermark_url: Optional[str]=None
    watermark_opacity: Optional[Any]=None
    tone_of_voice: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBrandKitsId(BaseModel):
    id: str = Field(..., max_length=100)
    organization_id: Optional[Union[int, float]]=None
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    logo_url: Optional[str]=None
    primary_color: Optional[str]=None
    secondary_color: Optional[str]=None
    accent_color: Optional[str]=None
    font_heading: Optional[str]=None
    font_body: Optional[str]=None
    watermark_url: Optional[str]=None
    watermark_opacity: Optional[Any]=None
    tone_of_voice: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBillingInvoices(BaseModel):
    user_id: Union[int, float] = Field(...)
    subscription_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    currency: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    payment_method: Optional[str]=None
    external_invoice_id: Optional[str]=None
    invoice_date_dt: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBillingInvoicesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    subscription_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    currency: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    payment_method: Optional[str]=None
    external_invoice_id: Optional[str]=None
    invoice_date_dt: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssetPerformanceMetrics(BaseModel):
    asset_id: Union[int, float] = Field(...)
    storefront_connection_id: Optional[Union[int, float]]=None
    metric_date: str = Field(..., max_length=100)
    views: Union[int, float] = Field(...)
    clicks: Union[int, float] = Field(...)
    conversions: Union[int, float] = Field(...)
    revenue: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssetPerformanceMetricsId(BaseModel):
    id: str = Field(..., max_length=100)
    asset_id: Union[int, float] = Field(...)
    storefront_connection_id: Optional[Union[int, float]]=None
    metric_date: str = Field(..., max_length=100)
    views: Union[int, float] = Field(...)
    clicks: Union[int, float] = Field(...)
    conversions: Union[int, float] = Field(...)
    revenue: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBatchJobs(BaseModel):
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    job_type: str = Field(..., max_length=30)
    style_template_id: Optional[Union[int, float]]=None
    total_items: Union[int, float] = Field(...)
    completed_items: Union[int, float] = Field(...)
    failed_items: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    total_credits_consumed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBatchJobsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    job_type: str = Field(..., max_length=30)
    style_template_id: Optional[Union[int, float]]=None
    total_items: Union[int, float] = Field(...)
    completed_items: Union[int, float] = Field(...)
    failed_items: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    total_credits_consumed: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProjects(BaseModel):
    user_id: Union[int, float] = Field(...)
    organization_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    product_category: Optional[str]=None
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrganizations(BaseModel):
    name: str = Field(..., max_length=255)
    owner_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrganizationsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    owner_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    message: str = Field(..., max_length=100)
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    message: str = Field(..., max_length=100)
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    organization_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    product_category: Optional[str]=None
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrganizationMembers(BaseModel):
    organization_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrganizationMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    organization_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptions(BaseModel):
    user_id: Union[int, float] = Field(...)
    plan: str = Field(..., max_length=30)
    credit_balance: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    plan: str = Field(..., max_length=30)
    credit_balance: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVideoScenes(BaseModel):
    video_project_id: Union[int, float] = Field(...)
    asset_id: Union[int, float] = Field(...)
    scene_order: Union[int, float] = Field(...)
    duration_ms: Union[int, float] = Field(...)
    transition_type: Optional[str]=None
    text_overlay: Optional[str]=None
    animation_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVideoScenesId(BaseModel):
    id: str = Field(..., max_length=100)
    video_project_id: Union[int, float] = Field(...)
    asset_id: Union[int, float] = Field(...)
    scene_order: Union[int, float] = Field(...)
    duration_ms: Union[int, float] = Field(...)
    transition_type: Optional[str]=None
    text_overlay: Optional[str]=None
    animation_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStorefrontConnections(BaseModel):
    user_id: Union[int, float] = Field(...)
    organization_id: Optional[Union[int, float]]=None
    platform: str = Field(..., max_length=50)
    store_name: Optional[str]=None
    store_url: Optional[str]=None
    access_token_hash: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    connected_at_dt: Optional[str]=None
    last_synced_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStorefrontConnectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    organization_id: Optional[Union[int, float]]=None
    platform: str = Field(..., max_length=50)
    store_name: Optional[str]=None
    store_url: Optional[str]=None
    access_token_hash: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    connected_at_dt: Optional[str]=None
    last_synced_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStyleTemplates(BaseModel):
    brand_kit_id: Optional[Union[int, float]]=None
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    template_type: str = Field(..., max_length=30)
    scene_preset: Optional[str]=None
    background_prompt: Optional[str]=None
    lighting_style: Optional[str]=None
    aspect_ratio: Optional[str]=None
    output_resolution: Optional[str]=None
    template_params: Optional[str]=None
    is_shared: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStyleTemplatesId(BaseModel):
    id: str = Field(..., max_length=100)
    brand_kit_id: Optional[Union[int, float]]=None
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    template_type: str = Field(..., max_length=30)
    scene_preset: Optional[str]=None
    background_prompt: Optional[str]=None
    lighting_style: Optional[str]=None
    aspect_ratio: Optional[str]=None
    output_resolution: Optional[str]=None
    template_params: Optional[str]=None
    is_shared: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVideoProjects(BaseModel):
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    video_template: Optional[str]=None
    aspect_ratio: str = Field(..., max_length=10)
    duration_seconds: Optional[Union[int, float]]=None
    music_track_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    output_asset_id: Optional[Union[int, float]]=None
    platform_preset: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVideoProjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    video_template: Optional[str]=None
    aspect_ratio: str = Field(..., max_length=10)
    duration_seconds: Optional[Union[int, float]]=None
    music_track_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    output_asset_id: Optional[Union[int, float]]=None
    platform_preset: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptionPlans(BaseModel):
    plan_name: str = Field(..., max_length=50)
    monthly_credits: Union[int, float] = Field(...)
    price_monthly: Any = Field(...)
    price_yearly: Any = Field(...)
    max_team_members: Union[int, float] = Field(...)
    max_projects: Union[int, float] = Field(...)
    max_resolution: str = Field(..., max_length=20)
    bulk_generation: Union[int, float] = Field(...)
    video_generation: Union[int, float] = Field(...)
    brand_kits_limit: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionPlansId(BaseModel):
    id: str = Field(..., max_length=100)
    plan_name: str = Field(..., max_length=50)
    monthly_credits: Union[int, float] = Field(...)
    price_monthly: Any = Field(...)
    price_yearly: Any = Field(...)
    max_team_members: Union[int, float] = Field(...)
    max_projects: Union[int, float] = Field(...)
    max_resolution: str = Field(..., max_length=20)
    bulk_generation: Union[int, float] = Field(...)
    video_generation: Union[int, float] = Field(...)
    brand_kits_limit: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetMusicTracksIdQueryParams(BaseModel):
    """Query parameter validation for get_music_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMusicTracksIdQueryParams(BaseModel):
    """Query parameter validation for delete_music_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCreditTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_credit_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCreditTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_credit_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetApiKeysIdQueryParams(BaseModel):
    """Query parameter validation for get_api_keys_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteApiKeysIdQueryParams(BaseModel):
    """Query parameter validation for delete_api_keys_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssetsIdQueryParams(BaseModel):
    """Query parameter validation for get_assets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_assets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAnalyticsEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_analytics_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAnalyticsEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_analytics_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiModelLibraryIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_model_library_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssetVersionsIdQueryParams(BaseModel):
    """Query parameter validation for get_asset_versions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssetVersionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_asset_versions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiModelLibraryIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_model_library_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssetTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_asset_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssetTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_asset_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssetPerformanceMetricsIdQueryParams(BaseModel):
    """Query parameter validation for get_asset_performance_metrics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGenerationJobsIdQueryParams(BaseModel):
    """Query parameter validation for get_generation_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGenerationJobsIdQueryParams(BaseModel):
    """Query parameter validation for delete_generation_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetApprovalWorkflowsIdQueryParams(BaseModel):
    """Query parameter validation for get_approval_workflows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteApprovalWorkflowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_approval_workflows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBatchJobItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_batch_job_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBatchJobItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_batch_job_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBrandKitsIdQueryParams(BaseModel):
    """Query parameter validation for get_brand_kits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBrandKitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_brand_kits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBillingInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_billing_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBillingInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_billing_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssetPerformanceMetricsIdQueryParams(BaseModel):
    """Query parameter validation for delete_asset_performance_metrics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBatchJobsIdQueryParams(BaseModel):
    """Query parameter validation for get_batch_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBatchJobsIdQueryParams(BaseModel):
    """Query parameter validation for delete_batch_jobs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrganizationsIdQueryParams(BaseModel):
    """Query parameter validation for get_organizations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrganizationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_organizations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrganizationMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_organization_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrganizationMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_organization_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVideoScenesIdQueryParams(BaseModel):
    """Query parameter validation for get_video_scenes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVideoScenesIdQueryParams(BaseModel):
    """Query parameter validation for delete_video_scenes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStorefrontConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_storefront_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStorefrontConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_storefront_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStyleTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for get_style_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVideoProjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_video_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStyleTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_style_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for get_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVideoProjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_video_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
