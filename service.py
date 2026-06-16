from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_generation_jobs(
    request: Request,
    db: Session,
):

    query = db.query(models.GenerationJobs)

    generation_jobs_all = query.all()
    generation_jobs_all = (
        [new_data.to_dict() for new_data in generation_jobs_all]
        if generation_jobs_all
        else generation_jobs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generation_jobs_all": generation_jobs_all},
    }
    return res


async def post_analytics_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostAnalyticsEvents,
):
    user_id: Union[int, float] = raw_data.user_id
    organization_id: Union[int, float] = raw_data.organization_id
    event_type: str = raw_data.event_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    event_metadata: str = raw_data.event_metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "entity_id": entity_id,
        "event_type": event_type,
        "entity_type": entity_type,
        "created_at_dt": created_at_dt,
        "event_metadata": event_metadata,
        "organization_id": organization_id,
    }
    new_analytics_events = models.AnalyticsEvents(**record_to_be_added)
    db.add(new_analytics_events)
    db.commit()
    db.refresh(new_analytics_events)
    analytics_events_inserted_record = new_analytics_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_inserted_record": analytics_events_inserted_record},
    }
    return res


async def get_asset_versions(
    request: Request,
    db: Session,
):

    query = db.query(models.AssetVersions)

    asset_versions_all = query.all()
    asset_versions_all = (
        [new_data.to_dict() for new_data in asset_versions_all]
        if asset_versions_all
        else asset_versions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_versions_all": asset_versions_all},
    }
    return res


async def get_music_tracks(
    request: Request,
    db: Session,
):

    query = db.query(models.MusicTracks)

    music_tracks_all = query.all()
    music_tracks_all = (
        [new_data.to_dict() for new_data in music_tracks_all]
        if music_tracks_all
        else music_tracks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_all": music_tracks_all},
    }
    return res


async def get_music_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicTracks)
    query = query.filter(and_(models.MusicTracks.id == id))

    music_tracks_one = query.first()

    music_tracks_one = (
        (
            music_tracks_one.to_dict()
            if hasattr(music_tracks_one, "to_dict")
            else vars(music_tracks_one)
        )
        if music_tracks_one
        else music_tracks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_one": music_tracks_one},
    }
    return res


async def post_music_tracks(
    request: Request,
    db: Session,
    raw_data: schemas.PostMusicTracks,
):
    title: str = raw_data.title
    artist: str = raw_data.artist
    genre: str = raw_data.genre
    mood: str = raw_data.mood
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    file_url: str = raw_data.file_url
    preview_url: str = raw_data.preview_url
    is_royalty_free: Union[int, float] = raw_data.is_royalty_free
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "mood": mood,
        "genre": genre,
        "title": title,
        "artist": artist,
        "file_url": file_url,
        "is_active": is_active,
        "preview_url": preview_url,
        "created_at_dt": created_at_dt,
        "is_royalty_free": is_royalty_free,
        "duration_seconds": duration_seconds,
    }
    new_music_tracks = models.MusicTracks(**record_to_be_added)
    db.add(new_music_tracks)
    db.commit()
    db.refresh(new_music_tracks)
    music_tracks_inserted_record = new_music_tracks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_inserted_record": music_tracks_inserted_record},
    }
    return res


async def post_credit_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostCreditTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    subscription_id: Union[int, float] = raw_data.subscription_id
    transaction_type: str = raw_data.transaction_type
    credits_delta: Union[int, float] = raw_data.credits_delta
    balance_after: Union[int, float] = raw_data.balance_after
    description: str = raw_data.description
    related_job_id: Union[int, float] = raw_data.related_job_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "description": description,
        "balance_after": balance_after,
        "created_at_dt": created_at_dt,
        "credits_delta": credits_delta,
        "related_job_id": related_job_id,
        "subscription_id": subscription_id,
        "transaction_type": transaction_type,
    }
    new_credit_transactions = models.CreditTransactions(**record_to_be_added)
    db.add(new_credit_transactions)
    db.commit()
    db.refresh(new_credit_transactions)
    credit_transactions_inserted_record = new_credit_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "credit_transactions_inserted_record": credit_transactions_inserted_record
        },
    }
    return res


async def put_music_tracks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMusicTracksId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    artist: str = raw_data.artist
    genre: str = raw_data.genre
    mood: str = raw_data.mood
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    file_url: str = raw_data.file_url
    preview_url: str = raw_data.preview_url
    is_royalty_free: Union[int, float] = raw_data.is_royalty_free
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MusicTracks)
    query = query.filter(and_(models.MusicTracks.id == id))
    music_tracks_edited_record = query.first()

    if music_tracks_edited_record:
        for key, value in {
            "id": id,
            "mood": mood,
            "genre": genre,
            "title": title,
            "artist": artist,
            "file_url": file_url,
            "is_active": is_active,
            "preview_url": preview_url,
            "created_at_dt": created_at_dt,
            "is_royalty_free": is_royalty_free,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(music_tracks_edited_record, key, value)

        db.commit()

        db.refresh(music_tracks_edited_record)

        music_tracks_edited_record = (
            music_tracks_edited_record.to_dict()
            if hasattr(music_tracks_edited_record, "to_dict")
            else vars(music_tracks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_edited_record": music_tracks_edited_record},
    }
    return res


async def delete_music_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MusicTracks)
    query = query.filter(and_(models.MusicTracks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        music_tracks_deleted = record_to_delete.to_dict()
    else:
        music_tracks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"music_tracks_deleted": music_tracks_deleted},
    }
    return res


async def get_credit_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.CreditTransactions)

    credit_transactions_all = query.all()
    credit_transactions_all = (
        [new_data.to_dict() for new_data in credit_transactions_all]
        if credit_transactions_all
        else credit_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"credit_transactions_all": credit_transactions_all},
    }
    return res


async def get_credit_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreditTransactions)
    query = query.filter(and_(models.CreditTransactions.id == id))

    credit_transactions_one = query.first()

    credit_transactions_one = (
        (
            credit_transactions_one.to_dict()
            if hasattr(credit_transactions_one, "to_dict")
            else vars(credit_transactions_one)
        )
        if credit_transactions_one
        else credit_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"credit_transactions_one": credit_transactions_one},
    }
    return res


async def get_asset_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.AssetTags)

    asset_tags_all = query.all()
    asset_tags_all = (
        [new_data.to_dict() for new_data in asset_tags_all]
        if asset_tags_all
        else asset_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_tags_all": asset_tags_all},
    }
    return res


async def put_credit_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCreditTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subscription_id: Union[int, float] = raw_data.subscription_id
    transaction_type: str = raw_data.transaction_type
    credits_delta: Union[int, float] = raw_data.credits_delta
    balance_after: Union[int, float] = raw_data.balance_after
    description: str = raw_data.description
    related_job_id: Union[int, float] = raw_data.related_job_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CreditTransactions)
    query = query.filter(and_(models.CreditTransactions.id == id))
    credit_transactions_edited_record = query.first()

    if credit_transactions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "description": description,
            "balance_after": balance_after,
            "created_at_dt": created_at_dt,
            "credits_delta": credits_delta,
            "related_job_id": related_job_id,
            "subscription_id": subscription_id,
            "transaction_type": transaction_type,
        }.items():
            setattr(credit_transactions_edited_record, key, value)

        db.commit()

        db.refresh(credit_transactions_edited_record)

        credit_transactions_edited_record = (
            credit_transactions_edited_record.to_dict()
            if hasattr(credit_transactions_edited_record, "to_dict")
            else vars(credit_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "credit_transactions_edited_record": credit_transactions_edited_record
        },
    }
    return res


async def delete_credit_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreditTransactions)
    query = query.filter(and_(models.CreditTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        credit_transactions_deleted = record_to_delete.to_dict()
    else:
        credit_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"credit_transactions_deleted": credit_transactions_deleted},
    }
    return res


async def get_api_keys(
    request: Request,
    db: Session,
):

    query = db.query(models.ApiKeys)

    api_keys_all = query.all()
    api_keys_all = (
        [new_data.to_dict() for new_data in api_keys_all]
        if api_keys_all
        else api_keys_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_keys_all": api_keys_all},
    }
    return res


async def get_api_keys_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ApiKeys)
    query = query.filter(and_(models.ApiKeys.id == id))

    api_keys_one = query.first()

    api_keys_one = (
        (
            api_keys_one.to_dict()
            if hasattr(api_keys_one, "to_dict")
            else vars(api_keys_one)
        )
        if api_keys_one
        else api_keys_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_keys_one": api_keys_one},
    }
    return res


async def post_api_keys(
    request: Request,
    db: Session,
    raw_data: schemas.PostApiKeys,
):
    user_id: Union[int, float] = raw_data.user_id
    key_name: str = raw_data.key_name
    key_hash: str = raw_data.key_hash
    key_prefix: str = raw_data.key_prefix
    last_used_at_dt: str = convert_to_datetime(raw_data.last_used_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "key_hash": key_hash,
        "key_name": key_name,
        "is_active": is_active,
        "key_prefix": key_prefix,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "last_used_at_dt": last_used_at_dt,
    }
    new_api_keys = models.ApiKeys(**record_to_be_added)
    db.add(new_api_keys)
    db.commit()
    db.refresh(new_api_keys)
    api_keys_inserted_record = new_api_keys.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_keys_inserted_record": api_keys_inserted_record},
    }
    return res


async def put_api_keys_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutApiKeysId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    key_name: str = raw_data.key_name
    key_hash: str = raw_data.key_hash
    key_prefix: str = raw_data.key_prefix
    last_used_at_dt: str = convert_to_datetime(raw_data.last_used_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ApiKeys)
    query = query.filter(and_(models.ApiKeys.id == id))
    api_keys_edited_record = query.first()

    if api_keys_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "key_hash": key_hash,
            "key_name": key_name,
            "is_active": is_active,
            "key_prefix": key_prefix,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "last_used_at_dt": last_used_at_dt,
        }.items():
            setattr(api_keys_edited_record, key, value)

        db.commit()

        db.refresh(api_keys_edited_record)

        api_keys_edited_record = (
            api_keys_edited_record.to_dict()
            if hasattr(api_keys_edited_record, "to_dict")
            else vars(api_keys_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_keys_edited_record": api_keys_edited_record},
    }
    return res


async def delete_api_keys_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ApiKeys)
    query = query.filter(and_(models.ApiKeys.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        api_keys_deleted = record_to_delete.to_dict()
    else:
        api_keys_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_keys_deleted": api_keys_deleted},
    }
    return res


async def get_assets(
    request: Request,
    db: Session,
):

    query = db.query(models.Assets)

    assets_all = query.all()
    assets_all = (
        [new_data.to_dict() for new_data in assets_all] if assets_all else assets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assets_all": assets_all},
    }
    return res


async def get_assets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Assets)
    query = query.filter(and_(models.Assets.id == id))

    assets_one = query.first()

    assets_one = (
        (assets_one.to_dict() if hasattr(assets_one, "to_dict") else vars(assets_one))
        if assets_one
        else assets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assets_one": assets_one},
    }
    return res


async def post_assets(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssets,
):
    project_id: Union[int, float] = raw_data.project_id
    job_id: Union[int, float] = raw_data.job_id
    uploader_user_id: Union[int, float] = raw_data.uploader_user_id
    asset_type: str = raw_data.asset_type
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    file_format: str = raw_data.file_format
    resolution: str = raw_data.resolution
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "job_id": job_id,
        "file_url": file_url,
        "asset_type": asset_type,
        "is_deleted": is_deleted,
        "project_id": project_id,
        "resolution": resolution,
        "file_format": file_format,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "file_size_bytes": file_size_bytes,
        "uploader_user_id": uploader_user_id,
    }
    new_assets = models.Assets(**record_to_be_added)
    db.add(new_assets)
    db.commit()
    db.refresh(new_assets)
    assets_inserted_record = new_assets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assets_inserted_record": assets_inserted_record},
    }
    return res


async def put_assets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssetsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    job_id: Union[int, float] = raw_data.job_id
    uploader_user_id: Union[int, float] = raw_data.uploader_user_id
    asset_type: str = raw_data.asset_type
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    file_format: str = raw_data.file_format
    resolution: str = raw_data.resolution
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    is_deleted: Union[int, float] = raw_data.is_deleted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Assets)
    query = query.filter(and_(models.Assets.id == id))
    assets_edited_record = query.first()

    if assets_edited_record:
        for key, value in {
            "id": id,
            "job_id": job_id,
            "file_url": file_url,
            "asset_type": asset_type,
            "is_deleted": is_deleted,
            "project_id": project_id,
            "resolution": resolution,
            "file_format": file_format,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "file_size_bytes": file_size_bytes,
            "uploader_user_id": uploader_user_id,
        }.items():
            setattr(assets_edited_record, key, value)

        db.commit()

        db.refresh(assets_edited_record)

        assets_edited_record = (
            assets_edited_record.to_dict()
            if hasattr(assets_edited_record, "to_dict")
            else vars(assets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assets_edited_record": assets_edited_record},
    }
    return res


async def delete_assets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Assets)
    query = query.filter(and_(models.Assets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        assets_deleted = record_to_delete.to_dict()
    else:
        assets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assets_deleted": assets_deleted},
    }
    return res


async def get_analytics_events(
    request: Request,
    db: Session,
):

    query = db.query(models.AnalyticsEvents)

    analytics_events_all = query.all()
    analytics_events_all = (
        [new_data.to_dict() for new_data in analytics_events_all]
        if analytics_events_all
        else analytics_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_all": analytics_events_all},
    }
    return res


async def get_analytics_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsEvents)
    query = query.filter(and_(models.AnalyticsEvents.id == id))

    analytics_events_one = query.first()

    analytics_events_one = (
        (
            analytics_events_one.to_dict()
            if hasattr(analytics_events_one, "to_dict")
            else vars(analytics_events_one)
        )
        if analytics_events_one
        else analytics_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_one": analytics_events_one},
    }
    return res


async def get_brand_kits(
    request: Request,
    db: Session,
):

    query = db.query(models.BrandKits)

    brand_kits_all = query.all()
    brand_kits_all = (
        [new_data.to_dict() for new_data in brand_kits_all]
        if brand_kits_all
        else brand_kits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_kits_all": brand_kits_all},
    }
    return res


async def put_analytics_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAnalyticsEventsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    organization_id: Union[int, float] = raw_data.organization_id
    event_type: str = raw_data.event_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    event_metadata: str = raw_data.event_metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AnalyticsEvents)
    query = query.filter(and_(models.AnalyticsEvents.id == id))
    analytics_events_edited_record = query.first()

    if analytics_events_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "entity_id": entity_id,
            "event_type": event_type,
            "entity_type": entity_type,
            "created_at_dt": created_at_dt,
            "event_metadata": event_metadata,
            "organization_id": organization_id,
        }.items():
            setattr(analytics_events_edited_record, key, value)

        db.commit()

        db.refresh(analytics_events_edited_record)

        analytics_events_edited_record = (
            analytics_events_edited_record.to_dict()
            if hasattr(analytics_events_edited_record, "to_dict")
            else vars(analytics_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_edited_record": analytics_events_edited_record},
    }
    return res


async def delete_analytics_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsEvents)
    query = query.filter(and_(models.AnalyticsEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        analytics_events_deleted = record_to_delete.to_dict()
    else:
        analytics_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_deleted": analytics_events_deleted},
    }
    return res


async def get_ai_model_library(
    request: Request,
    db: Session,
):

    query = db.query(models.AiModelLibrary)

    ai_model_library_all = query.all()
    ai_model_library_all = (
        [new_data.to_dict() for new_data in ai_model_library_all]
        if ai_model_library_all
        else ai_model_library_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_model_library_all": ai_model_library_all},
    }
    return res


async def get_ai_model_library_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiModelLibrary)
    query = query.filter(and_(models.AiModelLibrary.id == id))

    ai_model_library_one = query.first()

    ai_model_library_one = (
        (
            ai_model_library_one.to_dict()
            if hasattr(ai_model_library_one, "to_dict")
            else vars(ai_model_library_one)
        )
        if ai_model_library_one
        else ai_model_library_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_model_library_one": ai_model_library_one},
    }
    return res


async def get_batch_jobs(
    request: Request,
    db: Session,
):

    query = db.query(models.BatchJobs)

    batch_jobs_all = query.all()
    batch_jobs_all = (
        [new_data.to_dict() for new_data in batch_jobs_all]
        if batch_jobs_all
        else batch_jobs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_all": batch_jobs_all},
    }
    return res


async def get_asset_versions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetVersions)
    query = query.filter(and_(models.AssetVersions.id == id))

    asset_versions_one = query.first()

    asset_versions_one = (
        (
            asset_versions_one.to_dict()
            if hasattr(asset_versions_one, "to_dict")
            else vars(asset_versions_one)
        )
        if asset_versions_one
        else asset_versions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_versions_one": asset_versions_one},
    }
    return res


async def post_asset_versions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssetVersions,
):
    asset_id: Union[int, float] = raw_data.asset_id
    version_number: Union[int, float] = raw_data.version_number
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    change_notes: str = raw_data.change_notes
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "asset_id": asset_id,
        "file_url": file_url,
        "change_notes": change_notes,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "version_number": version_number,
        "created_by_user_id": created_by_user_id,
    }
    new_asset_versions = models.AssetVersions(**record_to_be_added)
    db.add(new_asset_versions)
    db.commit()
    db.refresh(new_asset_versions)
    asset_versions_inserted_record = new_asset_versions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_versions_inserted_record": asset_versions_inserted_record},
    }
    return res


async def put_asset_versions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssetVersionsId,
):
    id: str = raw_data.id
    asset_id: Union[int, float] = raw_data.asset_id
    version_number: Union[int, float] = raw_data.version_number
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    change_notes: str = raw_data.change_notes
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AssetVersions)
    query = query.filter(and_(models.AssetVersions.id == id))
    asset_versions_edited_record = query.first()

    if asset_versions_edited_record:
        for key, value in {
            "id": id,
            "asset_id": asset_id,
            "file_url": file_url,
            "change_notes": change_notes,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "version_number": version_number,
            "created_by_user_id": created_by_user_id,
        }.items():
            setattr(asset_versions_edited_record, key, value)

        db.commit()

        db.refresh(asset_versions_edited_record)

        asset_versions_edited_record = (
            asset_versions_edited_record.to_dict()
            if hasattr(asset_versions_edited_record, "to_dict")
            else vars(asset_versions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_versions_edited_record": asset_versions_edited_record},
    }
    return res


async def delete_asset_versions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetVersions)
    query = query.filter(and_(models.AssetVersions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        asset_versions_deleted = record_to_delete.to_dict()
    else:
        asset_versions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_versions_deleted": asset_versions_deleted},
    }
    return res


async def post_ai_model_library(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiModelLibrary,
):
    model_name: str = raw_data.model_name
    thumbnail_url: str = raw_data.thumbnail_url
    skin_tone: str = raw_data.skin_tone
    body_type: str = raw_data.body_type
    age_range: str = raw_data.age_range
    gender: str = raw_data.gender
    style_tags: str = raw_data.style_tags
    pose_type: str = raw_data.pose_type
    category_fit: str = raw_data.category_fit
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "gender": gender,
        "age_range": age_range,
        "body_type": body_type,
        "is_active": is_active,
        "pose_type": pose_type,
        "skin_tone": skin_tone,
        "model_name": model_name,
        "style_tags": style_tags,
        "category_fit": category_fit,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
    }
    new_ai_model_library = models.AiModelLibrary(**record_to_be_added)
    db.add(new_ai_model_library)
    db.commit()
    db.refresh(new_ai_model_library)
    ai_model_library_inserted_record = new_ai_model_library.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_model_library_inserted_record": ai_model_library_inserted_record},
    }
    return res


async def put_ai_model_library_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiModelLibraryId,
):
    id: str = raw_data.id
    model_name: str = raw_data.model_name
    thumbnail_url: str = raw_data.thumbnail_url
    skin_tone: str = raw_data.skin_tone
    body_type: str = raw_data.body_type
    age_range: str = raw_data.age_range
    gender: str = raw_data.gender
    style_tags: str = raw_data.style_tags
    pose_type: str = raw_data.pose_type
    category_fit: str = raw_data.category_fit
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AiModelLibrary)
    query = query.filter(and_(models.AiModelLibrary.id == id))
    ai_model_library_edited_record = query.first()

    if ai_model_library_edited_record:
        for key, value in {
            "id": id,
            "gender": gender,
            "age_range": age_range,
            "body_type": body_type,
            "is_active": is_active,
            "pose_type": pose_type,
            "skin_tone": skin_tone,
            "model_name": model_name,
            "style_tags": style_tags,
            "category_fit": category_fit,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
        }.items():
            setattr(ai_model_library_edited_record, key, value)

        db.commit()

        db.refresh(ai_model_library_edited_record)

        ai_model_library_edited_record = (
            ai_model_library_edited_record.to_dict()
            if hasattr(ai_model_library_edited_record, "to_dict")
            else vars(ai_model_library_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_model_library_edited_record": ai_model_library_edited_record},
    }
    return res


async def delete_ai_model_library_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiModelLibrary)
    query = query.filter(and_(models.AiModelLibrary.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_model_library_deleted = record_to_delete.to_dict()
    else:
        ai_model_library_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_model_library_deleted": ai_model_library_deleted},
    }
    return res


async def get_asset_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetTags)
    query = query.filter(and_(models.AssetTags.id == id))

    asset_tags_one = query.first()

    asset_tags_one = (
        (
            asset_tags_one.to_dict()
            if hasattr(asset_tags_one, "to_dict")
            else vars(asset_tags_one)
        )
        if asset_tags_one
        else asset_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_tags_one": asset_tags_one},
    }
    return res


async def post_asset_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssetTags,
):
    asset_id: Union[int, float] = raw_data.asset_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "asset_id": asset_id,
        "tag_name": tag_name,
        "created_at_dt": created_at_dt,
    }
    new_asset_tags = models.AssetTags(**record_to_be_added)
    db.add(new_asset_tags)
    db.commit()
    db.refresh(new_asset_tags)
    asset_tags_inserted_record = new_asset_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_tags_inserted_record": asset_tags_inserted_record},
    }
    return res


async def put_asset_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssetTagsId,
):
    id: str = raw_data.id
    asset_id: Union[int, float] = raw_data.asset_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AssetTags)
    query = query.filter(and_(models.AssetTags.id == id))
    asset_tags_edited_record = query.first()

    if asset_tags_edited_record:
        for key, value in {
            "id": id,
            "asset_id": asset_id,
            "tag_name": tag_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(asset_tags_edited_record, key, value)

        db.commit()

        db.refresh(asset_tags_edited_record)

        asset_tags_edited_record = (
            asset_tags_edited_record.to_dict()
            if hasattr(asset_tags_edited_record, "to_dict")
            else vars(asset_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_tags_edited_record": asset_tags_edited_record},
    }
    return res


async def delete_asset_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetTags)
    query = query.filter(and_(models.AssetTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        asset_tags_deleted = record_to_delete.to_dict()
    else:
        asset_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_tags_deleted": asset_tags_deleted},
    }
    return res


async def get_asset_performance_metrics(
    request: Request,
    db: Session,
):

    query = db.query(models.AssetPerformanceMetrics)

    asset_performance_metrics_all = query.all()
    asset_performance_metrics_all = (
        [new_data.to_dict() for new_data in asset_performance_metrics_all]
        if asset_performance_metrics_all
        else asset_performance_metrics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_performance_metrics_all": asset_performance_metrics_all},
    }
    return res


async def get_approval_workflows(
    request: Request,
    db: Session,
):

    query = db.query(models.ApprovalWorkflows)

    approval_workflows_all = query.all()
    approval_workflows_all = (
        [new_data.to_dict() for new_data in approval_workflows_all]
        if approval_workflows_all
        else approval_workflows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"approval_workflows_all": approval_workflows_all},
    }
    return res


async def get_batch_job_items(
    request: Request,
    db: Session,
):

    query = db.query(models.BatchJobItems)

    batch_job_items_all = query.all()
    batch_job_items_all = (
        [new_data.to_dict() for new_data in batch_job_items_all]
        if batch_job_items_all
        else batch_job_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_job_items_all": batch_job_items_all},
    }
    return res


async def get_billing_invoices(
    request: Request,
    db: Session,
):

    query = db.query(models.BillingInvoices)

    billing_invoices_all = query.all()
    billing_invoices_all = (
        [new_data.to_dict() for new_data in billing_invoices_all]
        if billing_invoices_all
        else billing_invoices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_all": billing_invoices_all},
    }
    return res


async def get_asset_performance_metrics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetPerformanceMetrics)
    query = query.filter(and_(models.AssetPerformanceMetrics.id == id))

    asset_performance_metrics_one = query.first()

    asset_performance_metrics_one = (
        (
            asset_performance_metrics_one.to_dict()
            if hasattr(asset_performance_metrics_one, "to_dict")
            else vars(asset_performance_metrics_one)
        )
        if asset_performance_metrics_one
        else asset_performance_metrics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_performance_metrics_one": asset_performance_metrics_one},
    }
    return res


async def get_generation_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GenerationJobs)
    query = query.filter(and_(models.GenerationJobs.id == id))

    generation_jobs_one = query.first()

    generation_jobs_one = (
        (
            generation_jobs_one.to_dict()
            if hasattr(generation_jobs_one, "to_dict")
            else vars(generation_jobs_one)
        )
        if generation_jobs_one
        else generation_jobs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generation_jobs_one": generation_jobs_one},
    }
    return res


async def post_generation_jobs(
    request: Request,
    db: Session,
    raw_data: schemas.PostGenerationJobs,
):
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    job_type: str = raw_data.job_type
    status: str = raw_data.status
    generation_params: str = raw_data.generation_params
    credits_consumed: Union[int, float] = raw_data.credits_consumed
    error_message: str = raw_data.error_message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "job_type": job_type,
        "project_id": project_id,
        "created_at_dt": created_at_dt,
        "error_message": error_message,
        "completed_at_dt": completed_at_dt,
        "credits_consumed": credits_consumed,
        "generation_params": generation_params,
    }
    new_generation_jobs = models.GenerationJobs(**record_to_be_added)
    db.add(new_generation_jobs)
    db.commit()
    db.refresh(new_generation_jobs)
    generation_jobs_inserted_record = new_generation_jobs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generation_jobs_inserted_record": generation_jobs_inserted_record},
    }
    return res


async def put_generation_jobs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGenerationJobsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    job_type: str = raw_data.job_type
    status: str = raw_data.status
    generation_params: str = raw_data.generation_params
    credits_consumed: Union[int, float] = raw_data.credits_consumed
    error_message: str = raw_data.error_message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.GenerationJobs)
    query = query.filter(and_(models.GenerationJobs.id == id))
    generation_jobs_edited_record = query.first()

    if generation_jobs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "job_type": job_type,
            "project_id": project_id,
            "created_at_dt": created_at_dt,
            "error_message": error_message,
            "completed_at_dt": completed_at_dt,
            "credits_consumed": credits_consumed,
            "generation_params": generation_params,
        }.items():
            setattr(generation_jobs_edited_record, key, value)

        db.commit()

        db.refresh(generation_jobs_edited_record)

        generation_jobs_edited_record = (
            generation_jobs_edited_record.to_dict()
            if hasattr(generation_jobs_edited_record, "to_dict")
            else vars(generation_jobs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generation_jobs_edited_record": generation_jobs_edited_record},
    }
    return res


async def delete_generation_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GenerationJobs)
    query = query.filter(and_(models.GenerationJobs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        generation_jobs_deleted = record_to_delete.to_dict()
    else:
        generation_jobs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generation_jobs_deleted": generation_jobs_deleted},
    }
    return res


async def get_approval_workflows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ApprovalWorkflows)
    query = query.filter(and_(models.ApprovalWorkflows.id == id))

    approval_workflows_one = query.first()

    approval_workflows_one = (
        (
            approval_workflows_one.to_dict()
            if hasattr(approval_workflows_one, "to_dict")
            else vars(approval_workflows_one)
        )
        if approval_workflows_one
        else approval_workflows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"approval_workflows_one": approval_workflows_one},
    }
    return res


async def post_approval_workflows(
    request: Request,
    db: Session,
    raw_data: schemas.PostApprovalWorkflows,
):
    project_id: Union[int, float] = raw_data.project_id
    asset_id: Union[int, float] = raw_data.asset_id
    submitted_by_user_id: Union[int, float] = raw_data.submitted_by_user_id
    reviewed_by_user_id: Union[int, float] = raw_data.reviewed_by_user_id
    status: str = raw_data.status
    reviewer_notes: str = raw_data.reviewer_notes
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    record_to_be_added = {
        "status": status,
        "asset_id": asset_id,
        "project_id": project_id,
        "reviewed_at_dt": reviewed_at_dt,
        "reviewer_notes": reviewer_notes,
        "submitted_at_dt": submitted_at_dt,
        "reviewed_by_user_id": reviewed_by_user_id,
        "submitted_by_user_id": submitted_by_user_id,
    }
    new_approval_workflows = models.ApprovalWorkflows(**record_to_be_added)
    db.add(new_approval_workflows)
    db.commit()
    db.refresh(new_approval_workflows)
    approval_workflows_inserted_record = new_approval_workflows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "approval_workflows_inserted_record": approval_workflows_inserted_record
        },
    }
    return res


async def put_approval_workflows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutApprovalWorkflowsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    asset_id: Union[int, float] = raw_data.asset_id
    submitted_by_user_id: Union[int, float] = raw_data.submitted_by_user_id
    reviewed_by_user_id: Union[int, float] = raw_data.reviewed_by_user_id
    status: str = raw_data.status
    reviewer_notes: str = raw_data.reviewer_notes
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    query = db.query(models.ApprovalWorkflows)
    query = query.filter(and_(models.ApprovalWorkflows.id == id))
    approval_workflows_edited_record = query.first()

    if approval_workflows_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "asset_id": asset_id,
            "project_id": project_id,
            "reviewed_at_dt": reviewed_at_dt,
            "reviewer_notes": reviewer_notes,
            "submitted_at_dt": submitted_at_dt,
            "reviewed_by_user_id": reviewed_by_user_id,
            "submitted_by_user_id": submitted_by_user_id,
        }.items():
            setattr(approval_workflows_edited_record, key, value)

        db.commit()

        db.refresh(approval_workflows_edited_record)

        approval_workflows_edited_record = (
            approval_workflows_edited_record.to_dict()
            if hasattr(approval_workflows_edited_record, "to_dict")
            else vars(approval_workflows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"approval_workflows_edited_record": approval_workflows_edited_record},
    }
    return res


async def delete_approval_workflows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ApprovalWorkflows)
    query = query.filter(and_(models.ApprovalWorkflows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        approval_workflows_deleted = record_to_delete.to_dict()
    else:
        approval_workflows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"approval_workflows_deleted": approval_workflows_deleted},
    }
    return res


async def get_batch_job_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BatchJobItems)
    query = query.filter(and_(models.BatchJobItems.id == id))

    batch_job_items_one = query.first()

    batch_job_items_one = (
        (
            batch_job_items_one.to_dict()
            if hasattr(batch_job_items_one, "to_dict")
            else vars(batch_job_items_one)
        )
        if batch_job_items_one
        else batch_job_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_job_items_one": batch_job_items_one},
    }
    return res


async def post_batch_job_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostBatchJobItems,
):
    batch_job_id: Union[int, float] = raw_data.batch_job_id
    generation_job_id: Union[int, float] = raw_data.generation_job_id
    source_asset_id: Union[int, float] = raw_data.source_asset_id
    item_order: Union[int, float] = raw_data.item_order
    status: str = raw_data.status
    error_message: str = raw_data.error_message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "item_order": item_order,
        "batch_job_id": batch_job_id,
        "created_at_dt": created_at_dt,
        "error_message": error_message,
        "source_asset_id": source_asset_id,
        "generation_job_id": generation_job_id,
    }
    new_batch_job_items = models.BatchJobItems(**record_to_be_added)
    db.add(new_batch_job_items)
    db.commit()
    db.refresh(new_batch_job_items)
    batch_job_items_inserted_record = new_batch_job_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_job_items_inserted_record": batch_job_items_inserted_record},
    }
    return res


async def put_batch_job_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBatchJobItemsId,
):
    id: str = raw_data.id
    batch_job_id: Union[int, float] = raw_data.batch_job_id
    generation_job_id: Union[int, float] = raw_data.generation_job_id
    source_asset_id: Union[int, float] = raw_data.source_asset_id
    item_order: Union[int, float] = raw_data.item_order
    status: str = raw_data.status
    error_message: str = raw_data.error_message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BatchJobItems)
    query = query.filter(and_(models.BatchJobItems.id == id))
    batch_job_items_edited_record = query.first()

    if batch_job_items_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "item_order": item_order,
            "batch_job_id": batch_job_id,
            "created_at_dt": created_at_dt,
            "error_message": error_message,
            "source_asset_id": source_asset_id,
            "generation_job_id": generation_job_id,
        }.items():
            setattr(batch_job_items_edited_record, key, value)

        db.commit()

        db.refresh(batch_job_items_edited_record)

        batch_job_items_edited_record = (
            batch_job_items_edited_record.to_dict()
            if hasattr(batch_job_items_edited_record, "to_dict")
            else vars(batch_job_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_job_items_edited_record": batch_job_items_edited_record},
    }
    return res


async def delete_batch_job_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BatchJobItems)
    query = query.filter(and_(models.BatchJobItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        batch_job_items_deleted = record_to_delete.to_dict()
    else:
        batch_job_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_job_items_deleted": batch_job_items_deleted},
    }
    return res


async def get_video_scenes(
    request: Request,
    db: Session,
):

    query = db.query(models.VideoScenes)

    video_scenes_all = query.all()
    video_scenes_all = (
        [new_data.to_dict() for new_data in video_scenes_all]
        if video_scenes_all
        else video_scenes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_scenes_all": video_scenes_all},
    }
    return res


async def get_brand_kits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandKits)
    query = query.filter(and_(models.BrandKits.id == id))

    brand_kits_one = query.first()

    brand_kits_one = (
        (
            brand_kits_one.to_dict()
            if hasattr(brand_kits_one, "to_dict")
            else vars(brand_kits_one)
        )
        if brand_kits_one
        else brand_kits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_kits_one": brand_kits_one},
    }
    return res


async def post_brand_kits(
    request: Request,
    db: Session,
    raw_data: schemas.PostBrandKits,
):
    organization_id: Union[int, float] = raw_data.organization_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    logo_url: str = raw_data.logo_url
    primary_color: str = raw_data.primary_color
    secondary_color: str = raw_data.secondary_color
    accent_color: str = raw_data.accent_color
    font_heading: str = raw_data.font_heading
    font_body: str = raw_data.font_body
    watermark_url: str = raw_data.watermark_url
    watermark_opacity: float = raw_data.watermark_opacity
    tone_of_voice: str = raw_data.tone_of_voice
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "logo_url": logo_url,
        "font_body": font_body,
        "is_default": is_default,
        "accent_color": accent_color,
        "font_heading": font_heading,
        "created_at_dt": created_at_dt,
        "primary_color": primary_color,
        "tone_of_voice": tone_of_voice,
        "updated_at_dt": updated_at_dt,
        "watermark_url": watermark_url,
        "organization_id": organization_id,
        "secondary_color": secondary_color,
        "watermark_opacity": watermark_opacity,
    }
    new_brand_kits = models.BrandKits(**record_to_be_added)
    db.add(new_brand_kits)
    db.commit()
    db.refresh(new_brand_kits)
    brand_kits_inserted_record = new_brand_kits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_kits_inserted_record": brand_kits_inserted_record},
    }
    return res


async def put_brand_kits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBrandKitsId,
):
    id: str = raw_data.id
    organization_id: Union[int, float] = raw_data.organization_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    logo_url: str = raw_data.logo_url
    primary_color: str = raw_data.primary_color
    secondary_color: str = raw_data.secondary_color
    accent_color: str = raw_data.accent_color
    font_heading: str = raw_data.font_heading
    font_body: str = raw_data.font_body
    watermark_url: str = raw_data.watermark_url
    watermark_opacity: float = raw_data.watermark_opacity
    tone_of_voice: str = raw_data.tone_of_voice
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BrandKits)
    query = query.filter(and_(models.BrandKits.id == id))
    brand_kits_edited_record = query.first()

    if brand_kits_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "logo_url": logo_url,
            "font_body": font_body,
            "is_default": is_default,
            "accent_color": accent_color,
            "font_heading": font_heading,
            "created_at_dt": created_at_dt,
            "primary_color": primary_color,
            "tone_of_voice": tone_of_voice,
            "updated_at_dt": updated_at_dt,
            "watermark_url": watermark_url,
            "organization_id": organization_id,
            "secondary_color": secondary_color,
            "watermark_opacity": watermark_opacity,
        }.items():
            setattr(brand_kits_edited_record, key, value)

        db.commit()

        db.refresh(brand_kits_edited_record)

        brand_kits_edited_record = (
            brand_kits_edited_record.to_dict()
            if hasattr(brand_kits_edited_record, "to_dict")
            else vars(brand_kits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_kits_edited_record": brand_kits_edited_record},
    }
    return res


async def delete_brand_kits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandKits)
    query = query.filter(and_(models.BrandKits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        brand_kits_deleted = record_to_delete.to_dict()
    else:
        brand_kits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_kits_deleted": brand_kits_deleted},
    }
    return res


async def get_billing_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillingInvoices)
    query = query.filter(and_(models.BillingInvoices.id == id))

    billing_invoices_one = query.first()

    billing_invoices_one = (
        (
            billing_invoices_one.to_dict()
            if hasattr(billing_invoices_one, "to_dict")
            else vars(billing_invoices_one)
        )
        if billing_invoices_one
        else billing_invoices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_one": billing_invoices_one},
    }
    return res


async def post_billing_invoices(
    request: Request,
    db: Session,
    raw_data: schemas.PostBillingInvoices,
):
    user_id: Union[int, float] = raw_data.user_id
    subscription_id: Union[int, float] = raw_data.subscription_id
    amount: float = raw_data.amount
    currency: str = raw_data.currency
    status: str = raw_data.status
    payment_method: str = raw_data.payment_method
    external_invoice_id: str = raw_data.external_invoice_id
    invoice_date_dt: str = convert_to_datetime(raw_data.invoice_date_dt)
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "status": status,
        "user_id": user_id,
        "currency": currency,
        "paid_at_dt": paid_at_dt,
        "created_at_dt": created_at_dt,
        "payment_method": payment_method,
        "invoice_date_dt": invoice_date_dt,
        "subscription_id": subscription_id,
        "external_invoice_id": external_invoice_id,
    }
    new_billing_invoices = models.BillingInvoices(**record_to_be_added)
    db.add(new_billing_invoices)
    db.commit()
    db.refresh(new_billing_invoices)
    billing_invoices_inserted_record = new_billing_invoices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_inserted_record": billing_invoices_inserted_record},
    }
    return res


async def put_billing_invoices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBillingInvoicesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subscription_id: Union[int, float] = raw_data.subscription_id
    amount: float = raw_data.amount
    currency: str = raw_data.currency
    status: str = raw_data.status
    payment_method: str = raw_data.payment_method
    external_invoice_id: str = raw_data.external_invoice_id
    invoice_date_dt: str = convert_to_datetime(raw_data.invoice_date_dt)
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BillingInvoices)
    query = query.filter(and_(models.BillingInvoices.id == id))
    billing_invoices_edited_record = query.first()

    if billing_invoices_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "status": status,
            "user_id": user_id,
            "currency": currency,
            "paid_at_dt": paid_at_dt,
            "created_at_dt": created_at_dt,
            "payment_method": payment_method,
            "invoice_date_dt": invoice_date_dt,
            "subscription_id": subscription_id,
            "external_invoice_id": external_invoice_id,
        }.items():
            setattr(billing_invoices_edited_record, key, value)

        db.commit()

        db.refresh(billing_invoices_edited_record)

        billing_invoices_edited_record = (
            billing_invoices_edited_record.to_dict()
            if hasattr(billing_invoices_edited_record, "to_dict")
            else vars(billing_invoices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_edited_record": billing_invoices_edited_record},
    }
    return res


async def delete_billing_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillingInvoices)
    query = query.filter(and_(models.BillingInvoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        billing_invoices_deleted = record_to_delete.to_dict()
    else:
        billing_invoices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_deleted": billing_invoices_deleted},
    }
    return res


async def post_asset_performance_metrics(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssetPerformanceMetrics,
):
    asset_id: Union[int, float] = raw_data.asset_id
    storefront_connection_id: Union[int, float] = raw_data.storefront_connection_id
    metric_date: str = convert_to_datetime(raw_data.metric_date)
    views: Union[int, float] = raw_data.views
    clicks: Union[int, float] = raw_data.clicks
    conversions: Union[int, float] = raw_data.conversions
    revenue: float = raw_data.revenue
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "views": views,
        "clicks": clicks,
        "revenue": revenue,
        "asset_id": asset_id,
        "conversions": conversions,
        "metric_date": metric_date,
        "created_at_dt": created_at_dt,
        "storefront_connection_id": storefront_connection_id,
    }
    new_asset_performance_metrics = models.AssetPerformanceMetrics(**record_to_be_added)
    db.add(new_asset_performance_metrics)
    db.commit()
    db.refresh(new_asset_performance_metrics)
    asset_performance_metrics_inserted_record = new_asset_performance_metrics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "asset_performance_metrics_inserted_record": asset_performance_metrics_inserted_record
        },
    }
    return res


async def put_asset_performance_metrics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssetPerformanceMetricsId,
):
    id: str = raw_data.id
    asset_id: Union[int, float] = raw_data.asset_id
    storefront_connection_id: Union[int, float] = raw_data.storefront_connection_id
    metric_date: str = convert_to_datetime(raw_data.metric_date)
    views: Union[int, float] = raw_data.views
    clicks: Union[int, float] = raw_data.clicks
    conversions: Union[int, float] = raw_data.conversions
    revenue: float = raw_data.revenue
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AssetPerformanceMetrics)
    query = query.filter(and_(models.AssetPerformanceMetrics.id == id))
    asset_performance_metrics_edited_record = query.first()

    if asset_performance_metrics_edited_record:
        for key, value in {
            "id": id,
            "views": views,
            "clicks": clicks,
            "revenue": revenue,
            "asset_id": asset_id,
            "conversions": conversions,
            "metric_date": metric_date,
            "created_at_dt": created_at_dt,
            "storefront_connection_id": storefront_connection_id,
        }.items():
            setattr(asset_performance_metrics_edited_record, key, value)

        db.commit()

        db.refresh(asset_performance_metrics_edited_record)

        asset_performance_metrics_edited_record = (
            asset_performance_metrics_edited_record.to_dict()
            if hasattr(asset_performance_metrics_edited_record, "to_dict")
            else vars(asset_performance_metrics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "asset_performance_metrics_edited_record": asset_performance_metrics_edited_record
        },
    }
    return res


async def delete_asset_performance_metrics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetPerformanceMetrics)
    query = query.filter(and_(models.AssetPerformanceMetrics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        asset_performance_metrics_deleted = record_to_delete.to_dict()
    else:
        asset_performance_metrics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "asset_performance_metrics_deleted": asset_performance_metrics_deleted
        },
    }
    return res


async def get_batch_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BatchJobs)
    query = query.filter(and_(models.BatchJobs.id == id))

    batch_jobs_one = query.first()

    batch_jobs_one = (
        (
            batch_jobs_one.to_dict()
            if hasattr(batch_jobs_one, "to_dict")
            else vars(batch_jobs_one)
        )
        if batch_jobs_one
        else batch_jobs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_one": batch_jobs_one},
    }
    return res


async def post_batch_jobs(
    request: Request,
    db: Session,
    raw_data: schemas.PostBatchJobs,
):
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    job_type: str = raw_data.job_type
    style_template_id: Union[int, float] = raw_data.style_template_id
    total_items: Union[int, float] = raw_data.total_items
    completed_items: Union[int, float] = raw_data.completed_items
    failed_items: Union[int, float] = raw_data.failed_items
    status: str = raw_data.status
    total_credits_consumed: Union[int, float] = raw_data.total_credits_consumed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "job_type": job_type,
        "project_id": project_id,
        "total_items": total_items,
        "failed_items": failed_items,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "completed_items": completed_items,
        "style_template_id": style_template_id,
        "total_credits_consumed": total_credits_consumed,
    }
    new_batch_jobs = models.BatchJobs(**record_to_be_added)
    db.add(new_batch_jobs)
    db.commit()
    db.refresh(new_batch_jobs)
    batch_jobs_inserted_record = new_batch_jobs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_inserted_record": batch_jobs_inserted_record},
    }
    return res


async def put_batch_jobs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBatchJobsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    job_type: str = raw_data.job_type
    style_template_id: Union[int, float] = raw_data.style_template_id
    total_items: Union[int, float] = raw_data.total_items
    completed_items: Union[int, float] = raw_data.completed_items
    failed_items: Union[int, float] = raw_data.failed_items
    status: str = raw_data.status
    total_credits_consumed: Union[int, float] = raw_data.total_credits_consumed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.BatchJobs)
    query = query.filter(and_(models.BatchJobs.id == id))
    batch_jobs_edited_record = query.first()

    if batch_jobs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "job_type": job_type,
            "project_id": project_id,
            "total_items": total_items,
            "failed_items": failed_items,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "completed_items": completed_items,
            "style_template_id": style_template_id,
            "total_credits_consumed": total_credits_consumed,
        }.items():
            setattr(batch_jobs_edited_record, key, value)

        db.commit()

        db.refresh(batch_jobs_edited_record)

        batch_jobs_edited_record = (
            batch_jobs_edited_record.to_dict()
            if hasattr(batch_jobs_edited_record, "to_dict")
            else vars(batch_jobs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_edited_record": batch_jobs_edited_record},
    }
    return res


async def delete_batch_jobs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BatchJobs)
    query = query.filter(and_(models.BatchJobs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        batch_jobs_deleted = record_to_delete.to_dict()
    else:
        batch_jobs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"batch_jobs_deleted": batch_jobs_deleted},
    }
    return res


async def get_projects(
    request: Request,
    db: Session,
):

    query = db.query(models.Projects)

    projects_all = query.all()
    projects_all = (
        [new_data.to_dict() for new_data in projects_all]
        if projects_all
        else projects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_all": projects_all},
    }
    return res


async def get_organizations(
    request: Request,
    db: Session,
):

    query = db.query(models.Organizations)

    organizations_all = query.all()
    organizations_all = (
        [new_data.to_dict() for new_data in organizations_all]
        if organizations_all
        else organizations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organizations_all": organizations_all},
    }
    return res


async def get_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    projects_one = query.first()

    projects_one = (
        (
            projects_one.to_dict()
            if hasattr(projects_one, "to_dict")
            else vars(projects_one)
        )
        if projects_one
        else projects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_one": projects_one},
    }
    return res


async def post_projects(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjects,
):
    user_id: Union[int, float] = raw_data.user_id
    organization_id: Union[int, float] = raw_data.organization_id
    name: str = raw_data.name
    description: str = raw_data.description
    product_category: str = raw_data.product_category
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "user_id": user_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "organization_id": organization_id,
        "product_category": product_category,
    }
    new_projects = models.Projects(**record_to_be_added)
    db.add(new_projects)
    db.commit()
    db.refresh(new_projects)
    projects_inserted_record = new_projects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_inserted_record": projects_inserted_record},
    }
    return res


async def get_organizations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Organizations)
    query = query.filter(and_(models.Organizations.id == id))

    organizations_one = query.first()

    organizations_one = (
        (
            organizations_one.to_dict()
            if hasattr(organizations_one, "to_dict")
            else vars(organizations_one)
        )
        if organizations_one
        else organizations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organizations_one": organizations_one},
    }
    return res


async def post_organizations(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrganizations,
):
    name: str = raw_data.name
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "created_at_dt": created_at_dt,
        "owner_user_id": owner_user_id,
        "updated_at_dt": updated_at_dt,
    }
    new_organizations = models.Organizations(**record_to_be_added)
    db.add(new_organizations)
    db.commit()
    db.refresh(new_organizations)
    organizations_inserted_record = new_organizations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organizations_inserted_record": organizations_inserted_record},
    }
    return res


async def put_organizations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrganizationsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Organizations)
    query = query.filter(and_(models.Organizations.id == id))
    organizations_edited_record = query.first()

    if organizations_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "created_at_dt": created_at_dt,
            "owner_user_id": owner_user_id,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(organizations_edited_record, key, value)

        db.commit()

        db.refresh(organizations_edited_record)

        organizations_edited_record = (
            organizations_edited_record.to_dict()
            if hasattr(organizations_edited_record, "to_dict")
            else vars(organizations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organizations_edited_record": organizations_edited_record},
    }
    return res


async def delete_organizations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Organizations)
    query = query.filter(and_(models.Organizations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        organizations_deleted = record_to_delete.to_dict()
    else:
        organizations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organizations_deleted": organizations_deleted},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    message: str = raw_data.message
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
        "related_entity_id": related_entity_id,
        "related_entity_type": related_entity_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    message: str = raw_data.message
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
            "related_entity_id": related_entity_id,
            "related_entity_type": related_entity_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def put_projects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    organization_id: Union[int, float] = raw_data.organization_id
    name: str = raw_data.name
    description: str = raw_data.description
    product_category: str = raw_data.product_category
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))
    projects_edited_record = query.first()

    if projects_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "user_id": user_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "organization_id": organization_id,
            "product_category": product_category,
        }.items():
            setattr(projects_edited_record, key, value)

        db.commit()

        db.refresh(projects_edited_record)

        projects_edited_record = (
            projects_edited_record.to_dict()
            if hasattr(projects_edited_record, "to_dict")
            else vars(projects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_edited_record": projects_edited_record},
    }
    return res


async def delete_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        projects_deleted = record_to_delete.to_dict()
    else:
        projects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_deleted": projects_deleted},
    }
    return res


async def get_organization_members(
    request: Request,
    db: Session,
):

    query = db.query(models.OrganizationMembers)

    organization_members_all = query.all()
    organization_members_all = (
        [new_data.to_dict() for new_data in organization_members_all]
        if organization_members_all
        else organization_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organization_members_all": organization_members_all},
    }
    return res


async def get_organization_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrganizationMembers)
    query = query.filter(and_(models.OrganizationMembers.id == id))

    organization_members_one = query.first()

    organization_members_one = (
        (
            organization_members_one.to_dict()
            if hasattr(organization_members_one, "to_dict")
            else vars(organization_members_one)
        )
        if organization_members_one
        else organization_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organization_members_one": organization_members_one},
    }
    return res


async def post_organization_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrganizationMembers,
):
    organization_id: Union[int, float] = raw_data.organization_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "joined_at_dt": joined_at_dt,
        "organization_id": organization_id,
    }
    new_organization_members = models.OrganizationMembers(**record_to_be_added)
    db.add(new_organization_members)
    db.commit()
    db.refresh(new_organization_members)
    organization_members_inserted_record = new_organization_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "organization_members_inserted_record": organization_members_inserted_record
        },
    }
    return res


async def put_organization_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrganizationMembersId,
):
    id: str = raw_data.id
    organization_id: Union[int, float] = raw_data.organization_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.OrganizationMembers)
    query = query.filter(and_(models.OrganizationMembers.id == id))
    organization_members_edited_record = query.first()

    if organization_members_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "joined_at_dt": joined_at_dt,
            "organization_id": organization_id,
        }.items():
            setattr(organization_members_edited_record, key, value)

        db.commit()

        db.refresh(organization_members_edited_record)

        organization_members_edited_record = (
            organization_members_edited_record.to_dict()
            if hasattr(organization_members_edited_record, "to_dict")
            else vars(organization_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "organization_members_edited_record": organization_members_edited_record
        },
    }
    return res


async def delete_organization_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrganizationMembers)
    query = query.filter(and_(models.OrganizationMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        organization_members_deleted = record_to_delete.to_dict()
    else:
        organization_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"organization_members_deleted": organization_members_deleted},
    }
    return res


async def get_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Subscriptions)

    subscriptions_all = query.all()
    subscriptions_all = (
        [new_data.to_dict() for new_data in subscriptions_all]
        if subscriptions_all
        else subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_all": subscriptions_all},
    }
    return res


async def get_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    subscriptions_one = query.first()

    subscriptions_one = (
        (
            subscriptions_one.to_dict()
            if hasattr(subscriptions_one, "to_dict")
            else vars(subscriptions_one)
        )
        if subscriptions_one
        else subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_one": subscriptions_one},
    }
    return res


async def post_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    plan: str = raw_data.plan
    credit_balance: Union[int, float] = raw_data.credit_balance
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "plan": plan,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "credit_balance": credit_balance,
    }
    new_subscriptions = models.Subscriptions(**record_to_be_added)
    db.add(new_subscriptions)
    db.commit()
    db.refresh(new_subscriptions)
    subscriptions_inserted_record = new_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_inserted_record": subscriptions_inserted_record},
    }
    return res


async def put_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    plan: str = raw_data.plan
    credit_balance: Union[int, float] = raw_data.credit_balance
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))
    subscriptions_edited_record = query.first()

    if subscriptions_edited_record:
        for key, value in {
            "id": id,
            "plan": plan,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "credit_balance": credit_balance,
        }.items():
            setattr(subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(subscriptions_edited_record)

        subscriptions_edited_record = (
            subscriptions_edited_record.to_dict()
            if hasattr(subscriptions_edited_record, "to_dict")
            else vars(subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_edited_record": subscriptions_edited_record},
    }
    return res


async def delete_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscriptions_deleted = record_to_delete.to_dict()
    else:
        subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_deleted": subscriptions_deleted},
    }
    return res


async def get_video_scenes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VideoScenes)
    query = query.filter(and_(models.VideoScenes.id == id))

    video_scenes_one = query.first()

    video_scenes_one = (
        (
            video_scenes_one.to_dict()
            if hasattr(video_scenes_one, "to_dict")
            else vars(video_scenes_one)
        )
        if video_scenes_one
        else video_scenes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_scenes_one": video_scenes_one},
    }
    return res


async def post_video_scenes(
    request: Request,
    db: Session,
    raw_data: schemas.PostVideoScenes,
):
    video_project_id: Union[int, float] = raw_data.video_project_id
    asset_id: Union[int, float] = raw_data.asset_id
    scene_order: Union[int, float] = raw_data.scene_order
    duration_ms: Union[int, float] = raw_data.duration_ms
    transition_type: str = raw_data.transition_type
    text_overlay: str = raw_data.text_overlay
    animation_type: str = raw_data.animation_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "asset_id": asset_id,
        "duration_ms": duration_ms,
        "scene_order": scene_order,
        "text_overlay": text_overlay,
        "created_at_dt": created_at_dt,
        "animation_type": animation_type,
        "transition_type": transition_type,
        "video_project_id": video_project_id,
    }
    new_video_scenes = models.VideoScenes(**record_to_be_added)
    db.add(new_video_scenes)
    db.commit()
    db.refresh(new_video_scenes)
    video_scenes_inserted_record = new_video_scenes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_scenes_inserted_record": video_scenes_inserted_record},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def put_video_scenes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVideoScenesId,
):
    id: str = raw_data.id
    video_project_id: Union[int, float] = raw_data.video_project_id
    asset_id: Union[int, float] = raw_data.asset_id
    scene_order: Union[int, float] = raw_data.scene_order
    duration_ms: Union[int, float] = raw_data.duration_ms
    transition_type: str = raw_data.transition_type
    text_overlay: str = raw_data.text_overlay
    animation_type: str = raw_data.animation_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.VideoScenes)
    query = query.filter(and_(models.VideoScenes.id == id))
    video_scenes_edited_record = query.first()

    if video_scenes_edited_record:
        for key, value in {
            "id": id,
            "asset_id": asset_id,
            "duration_ms": duration_ms,
            "scene_order": scene_order,
            "text_overlay": text_overlay,
            "created_at_dt": created_at_dt,
            "animation_type": animation_type,
            "transition_type": transition_type,
            "video_project_id": video_project_id,
        }.items():
            setattr(video_scenes_edited_record, key, value)

        db.commit()

        db.refresh(video_scenes_edited_record)

        video_scenes_edited_record = (
            video_scenes_edited_record.to_dict()
            if hasattr(video_scenes_edited_record, "to_dict")
            else vars(video_scenes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_scenes_edited_record": video_scenes_edited_record},
    }
    return res


async def get_storefront_connections(
    request: Request,
    db: Session,
):

    query = db.query(models.StorefrontConnections)

    storefront_connections_all = query.all()
    storefront_connections_all = (
        [new_data.to_dict() for new_data in storefront_connections_all]
        if storefront_connections_all
        else storefront_connections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"storefront_connections_all": storefront_connections_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def delete_video_scenes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VideoScenes)
    query = query.filter(and_(models.VideoScenes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        video_scenes_deleted = record_to_delete.to_dict()
    else:
        video_scenes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_scenes_deleted": video_scenes_deleted},
    }
    return res


async def get_storefront_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StorefrontConnections)
    query = query.filter(and_(models.StorefrontConnections.id == id))

    storefront_connections_one = query.first()

    storefront_connections_one = (
        (
            storefront_connections_one.to_dict()
            if hasattr(storefront_connections_one, "to_dict")
            else vars(storefront_connections_one)
        )
        if storefront_connections_one
        else storefront_connections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"storefront_connections_one": storefront_connections_one},
    }
    return res


async def post_storefront_connections(
    request: Request,
    db: Session,
    raw_data: schemas.PostStorefrontConnections,
):
    user_id: Union[int, float] = raw_data.user_id
    organization_id: Union[int, float] = raw_data.organization_id
    platform: str = raw_data.platform
    store_name: str = raw_data.store_name
    store_url: str = raw_data.store_url
    access_token_hash: str = raw_data.access_token_hash
    is_active: Union[int, float] = raw_data.is_active
    connected_at_dt: str = convert_to_datetime(raw_data.connected_at_dt)
    last_synced_at_dt: str = convert_to_datetime(raw_data.last_synced_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "platform": platform,
        "is_active": is_active,
        "store_url": store_url,
        "store_name": store_name,
        "connected_at_dt": connected_at_dt,
        "organization_id": organization_id,
        "access_token_hash": access_token_hash,
        "last_synced_at_dt": last_synced_at_dt,
    }
    new_storefront_connections = models.StorefrontConnections(**record_to_be_added)
    db.add(new_storefront_connections)
    db.commit()
    db.refresh(new_storefront_connections)
    storefront_connections_inserted_record = new_storefront_connections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "storefront_connections_inserted_record": storefront_connections_inserted_record
        },
    }
    return res


async def put_storefront_connections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStorefrontConnectionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    organization_id: Union[int, float] = raw_data.organization_id
    platform: str = raw_data.platform
    store_name: str = raw_data.store_name
    store_url: str = raw_data.store_url
    access_token_hash: str = raw_data.access_token_hash
    is_active: Union[int, float] = raw_data.is_active
    connected_at_dt: str = convert_to_datetime(raw_data.connected_at_dt)
    last_synced_at_dt: str = convert_to_datetime(raw_data.last_synced_at_dt)

    query = db.query(models.StorefrontConnections)
    query = query.filter(and_(models.StorefrontConnections.id == id))
    storefront_connections_edited_record = query.first()

    if storefront_connections_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "platform": platform,
            "is_active": is_active,
            "store_url": store_url,
            "store_name": store_name,
            "connected_at_dt": connected_at_dt,
            "organization_id": organization_id,
            "access_token_hash": access_token_hash,
            "last_synced_at_dt": last_synced_at_dt,
        }.items():
            setattr(storefront_connections_edited_record, key, value)

        db.commit()

        db.refresh(storefront_connections_edited_record)

        storefront_connections_edited_record = (
            storefront_connections_edited_record.to_dict()
            if hasattr(storefront_connections_edited_record, "to_dict")
            else vars(storefront_connections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "storefront_connections_edited_record": storefront_connections_edited_record
        },
    }
    return res


async def delete_storefront_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StorefrontConnections)
    query = query.filter(and_(models.StorefrontConnections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        storefront_connections_deleted = record_to_delete.to_dict()
    else:
        storefront_connections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"storefront_connections_deleted": storefront_connections_deleted},
    }
    return res


async def get_style_templates(
    request: Request,
    db: Session,
):

    query = db.query(models.StyleTemplates)

    style_templates_all = query.all()
    style_templates_all = (
        [new_data.to_dict() for new_data in style_templates_all]
        if style_templates_all
        else style_templates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_templates_all": style_templates_all},
    }
    return res


async def get_video_projects(
    request: Request,
    db: Session,
):

    query = db.query(models.VideoProjects)

    video_projects_all = query.all()
    video_projects_all = (
        [new_data.to_dict() for new_data in video_projects_all]
        if video_projects_all
        else video_projects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_projects_all": video_projects_all},
    }
    return res


async def get_style_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StyleTemplates)
    query = query.filter(and_(models.StyleTemplates.id == id))

    style_templates_one = query.first()

    style_templates_one = (
        (
            style_templates_one.to_dict()
            if hasattr(style_templates_one, "to_dict")
            else vars(style_templates_one)
        )
        if style_templates_one
        else style_templates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_templates_one": style_templates_one},
    }
    return res


async def get_video_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VideoProjects)
    query = query.filter(and_(models.VideoProjects.id == id))

    video_projects_one = query.first()

    video_projects_one = (
        (
            video_projects_one.to_dict()
            if hasattr(video_projects_one, "to_dict")
            else vars(video_projects_one)
        )
        if video_projects_one
        else video_projects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_projects_one": video_projects_one},
    }
    return res


async def get_subscription_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.SubscriptionPlans)

    subscription_plans_all = query.all()
    subscription_plans_all = (
        [new_data.to_dict() for new_data in subscription_plans_all]
        if subscription_plans_all
        else subscription_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_all": subscription_plans_all},
    }
    return res


async def post_style_templates(
    request: Request,
    db: Session,
    raw_data: schemas.PostStyleTemplates,
):
    brand_kit_id: Union[int, float] = raw_data.brand_kit_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    template_type: str = raw_data.template_type
    scene_preset: str = raw_data.scene_preset
    background_prompt: str = raw_data.background_prompt
    lighting_style: str = raw_data.lighting_style
    aspect_ratio: str = raw_data.aspect_ratio
    output_resolution: str = raw_data.output_resolution
    template_params: str = raw_data.template_params
    is_shared: Union[int, float] = raw_data.is_shared
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "is_shared": is_shared,
        "aspect_ratio": aspect_ratio,
        "brand_kit_id": brand_kit_id,
        "scene_preset": scene_preset,
        "created_at_dt": created_at_dt,
        "template_type": template_type,
        "updated_at_dt": updated_at_dt,
        "lighting_style": lighting_style,
        "template_params": template_params,
        "background_prompt": background_prompt,
        "output_resolution": output_resolution,
    }
    new_style_templates = models.StyleTemplates(**record_to_be_added)
    db.add(new_style_templates)
    db.commit()
    db.refresh(new_style_templates)
    style_templates_inserted_record = new_style_templates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_templates_inserted_record": style_templates_inserted_record},
    }
    return res


async def put_style_templates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStyleTemplatesId,
):
    id: str = raw_data.id
    brand_kit_id: Union[int, float] = raw_data.brand_kit_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    template_type: str = raw_data.template_type
    scene_preset: str = raw_data.scene_preset
    background_prompt: str = raw_data.background_prompt
    lighting_style: str = raw_data.lighting_style
    aspect_ratio: str = raw_data.aspect_ratio
    output_resolution: str = raw_data.output_resolution
    template_params: str = raw_data.template_params
    is_shared: Union[int, float] = raw_data.is_shared
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StyleTemplates)
    query = query.filter(and_(models.StyleTemplates.id == id))
    style_templates_edited_record = query.first()

    if style_templates_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "is_shared": is_shared,
            "aspect_ratio": aspect_ratio,
            "brand_kit_id": brand_kit_id,
            "scene_preset": scene_preset,
            "created_at_dt": created_at_dt,
            "template_type": template_type,
            "updated_at_dt": updated_at_dt,
            "lighting_style": lighting_style,
            "template_params": template_params,
            "background_prompt": background_prompt,
            "output_resolution": output_resolution,
        }.items():
            setattr(style_templates_edited_record, key, value)

        db.commit()

        db.refresh(style_templates_edited_record)

        style_templates_edited_record = (
            style_templates_edited_record.to_dict()
            if hasattr(style_templates_edited_record, "to_dict")
            else vars(style_templates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_templates_edited_record": style_templates_edited_record},
    }
    return res


async def delete_style_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StyleTemplates)
    query = query.filter(and_(models.StyleTemplates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        style_templates_deleted = record_to_delete.to_dict()
    else:
        style_templates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"style_templates_deleted": style_templates_deleted},
    }
    return res


async def post_video_projects(
    request: Request,
    db: Session,
    raw_data: schemas.PostVideoProjects,
):
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    video_template: str = raw_data.video_template
    aspect_ratio: str = raw_data.aspect_ratio
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    music_track_id: Union[int, float] = raw_data.music_track_id
    status: str = raw_data.status
    output_asset_id: Union[int, float] = raw_data.output_asset_id
    platform_preset: str = raw_data.platform_preset
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "user_id": user_id,
        "project_id": project_id,
        "aspect_ratio": aspect_ratio,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "music_track_id": music_track_id,
        "video_template": video_template,
        "output_asset_id": output_asset_id,
        "platform_preset": platform_preset,
        "duration_seconds": duration_seconds,
    }
    new_video_projects = models.VideoProjects(**record_to_be_added)
    db.add(new_video_projects)
    db.commit()
    db.refresh(new_video_projects)
    video_projects_inserted_record = new_video_projects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_projects_inserted_record": video_projects_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def put_video_projects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVideoProjectsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    video_template: str = raw_data.video_template
    aspect_ratio: str = raw_data.aspect_ratio
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    music_track_id: Union[int, float] = raw_data.music_track_id
    status: str = raw_data.status
    output_asset_id: Union[int, float] = raw_data.output_asset_id
    platform_preset: str = raw_data.platform_preset
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.VideoProjects)
    query = query.filter(and_(models.VideoProjects.id == id))
    video_projects_edited_record = query.first()

    if video_projects_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "user_id": user_id,
            "project_id": project_id,
            "aspect_ratio": aspect_ratio,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "music_track_id": music_track_id,
            "video_template": video_template,
            "output_asset_id": output_asset_id,
            "platform_preset": platform_preset,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(video_projects_edited_record, key, value)

        db.commit()

        db.refresh(video_projects_edited_record)

        video_projects_edited_record = (
            video_projects_edited_record.to_dict()
            if hasattr(video_projects_edited_record, "to_dict")
            else vars(video_projects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_projects_edited_record": video_projects_edited_record},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    subscription_plans_one = query.first()

    subscription_plans_one = (
        (
            subscription_plans_one.to_dict()
            if hasattr(subscription_plans_one, "to_dict")
            else vars(subscription_plans_one)
        )
        if subscription_plans_one
        else subscription_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_one": subscription_plans_one},
    }
    return res


async def post_subscription_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptionPlans,
):
    plan_name: str = raw_data.plan_name
    monthly_credits: Union[int, float] = raw_data.monthly_credits
    price_monthly: float = raw_data.price_monthly
    price_yearly: float = raw_data.price_yearly
    max_team_members: Union[int, float] = raw_data.max_team_members
    max_projects: Union[int, float] = raw_data.max_projects
    max_resolution: str = raw_data.max_resolution
    bulk_generation: Union[int, float] = raw_data.bulk_generation
    video_generation: Union[int, float] = raw_data.video_generation
    brand_kits_limit: Union[int, float] = raw_data.brand_kits_limit
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "plan_name": plan_name,
        "max_projects": max_projects,
        "price_yearly": price_yearly,
        "created_at_dt": created_at_dt,
        "price_monthly": price_monthly,
        "max_resolution": max_resolution,
        "bulk_generation": bulk_generation,
        "monthly_credits": monthly_credits,
        "brand_kits_limit": brand_kits_limit,
        "max_team_members": max_team_members,
        "video_generation": video_generation,
    }
    new_subscription_plans = models.SubscriptionPlans(**record_to_be_added)
    db.add(new_subscription_plans)
    db.commit()
    db.refresh(new_subscription_plans)
    subscription_plans_inserted_record = new_subscription_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "subscription_plans_inserted_record": subscription_plans_inserted_record
        },
    }
    return res


async def put_subscription_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionPlansId,
):
    id: str = raw_data.id
    plan_name: str = raw_data.plan_name
    monthly_credits: Union[int, float] = raw_data.monthly_credits
    price_monthly: float = raw_data.price_monthly
    price_yearly: float = raw_data.price_yearly
    max_team_members: Union[int, float] = raw_data.max_team_members
    max_projects: Union[int, float] = raw_data.max_projects
    max_resolution: str = raw_data.max_resolution
    bulk_generation: Union[int, float] = raw_data.bulk_generation
    video_generation: Union[int, float] = raw_data.video_generation
    brand_kits_limit: Union[int, float] = raw_data.brand_kits_limit
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))
    subscription_plans_edited_record = query.first()

    if subscription_plans_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "plan_name": plan_name,
            "max_projects": max_projects,
            "price_yearly": price_yearly,
            "created_at_dt": created_at_dt,
            "price_monthly": price_monthly,
            "max_resolution": max_resolution,
            "bulk_generation": bulk_generation,
            "monthly_credits": monthly_credits,
            "brand_kits_limit": brand_kits_limit,
            "max_team_members": max_team_members,
            "video_generation": video_generation,
        }.items():
            setattr(subscription_plans_edited_record, key, value)

        db.commit()

        db.refresh(subscription_plans_edited_record)

        subscription_plans_edited_record = (
            subscription_plans_edited_record.to_dict()
            if hasattr(subscription_plans_edited_record, "to_dict")
            else vars(subscription_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_edited_record": subscription_plans_edited_record},
    }
    return res


async def delete_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscription_plans_deleted = record_to_delete.to_dict()
    else:
        subscription_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_deleted": subscription_plans_deleted},
    }
    return res


async def delete_video_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VideoProjects)
    query = query.filter(and_(models.VideoProjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        video_projects_deleted = record_to_delete.to_dict()
    else:
        video_projects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"video_projects_deleted": video_projects_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
