from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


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


async def get_campaigns(request: Request, db: Session):

    query = db.query(models.Campaigns)

    campaigns_all = query.all()
    campaigns_all = (
        [new_data.to_dict() for new_data in campaigns_all]
        if campaigns_all
        else campaigns_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"campaigns_all": campaigns_all},
    }
    return res


async def get_campaigns_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Campaigns)
    query = query.filter(and_(models.Campaigns.id == id))

    campaigns_one = query.first()

    campaigns_one = (
        (
            campaigns_one.to_dict()
            if hasattr(campaigns_one, "to_dict")
            else vars(campaigns_one)
        )
        if campaigns_one
        else campaigns_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"campaigns_one": campaigns_one},
    }
    return res


async def post_campaigns(
    request: Request,
    db: Session,
    raw_data: schemas.PostCampaigns,
):
    brand_id: Union[int, float] = raw_data.brand_id
    title: str = raw_data.title
    total_budget: float = raw_data.total_budget
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "brand_id": brand_id,
        "total_budget": total_budget,
        "created_at_dt": created_at_dt,
    }
    new_campaigns = models.Campaigns(**record_to_be_added)
    db.add(new_campaigns)
    db.commit()
    # db.refresh(new_campaigns)
    campaigns_inserted_record = new_campaigns.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"campaigns_inserted_record": campaigns_inserted_record},
    }
    return res


async def put_campaigns_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCampaignsId,
):
    id: Union[int, float] = raw_data.id
    brand_id: Union[int, float] = raw_data.brand_id
    title: str = raw_data.title
    total_budget: float = raw_data.total_budget
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Campaigns)
    query = query.filter(and_(models.Campaigns.id == id))
    campaigns_edited_record = query.first()

    if campaigns_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "brand_id": brand_id,
            "total_budget": total_budget,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(campaigns_edited_record, key, value)

        db.commit()

        # db.refresh(campaigns_edited_record)

        campaigns_edited_record = (
            campaigns_edited_record.to_dict()
            if hasattr(campaigns_edited_record, "to_dict")
            else vars(campaigns_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"campaigns_edited_record": campaigns_edited_record},
    }
    return res


async def delete_campaigns_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Campaigns)
    query = query.filter(and_(models.Campaigns.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        campaigns_deleted = record_to_delete.to_dict()
    else:
        campaigns_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"campaigns_deleted": campaigns_deleted},
    }
    return res


async def get_brands(request: Request, db: Session):

    query = db.query(models.Brands)

    brands_all = query.all()
    brands_all = (
        [new_data.to_dict() for new_data in brands_all] if brands_all else brands_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_all": brands_all},
    }
    return res


async def get_brands_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Brands)
    query = query.filter(and_(models.Brands.id == id))

    brands_one = query.first()

    brands_one = (
        (brands_one.to_dict() if hasattr(brands_one, "to_dict") else vars(brands_one))
        if brands_one
        else brands_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_one": brands_one},
    }
    return res


async def post_brands(
    request: Request,
    db: Session,
    raw_data: schemas.PostBrands,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_brands = models.Brands(**record_to_be_added)
    db.add(new_brands)
    db.commit()
    # db.refresh(new_brands)
    brands_inserted_record = new_brands.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_inserted_record": brands_inserted_record},
    }
    return res


async def put_brands_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBrandsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Brands)
    query = query.filter(and_(models.Brands.id == id))
    brands_edited_record = query.first()

    if brands_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(brands_edited_record, key, value)

        db.commit()

        # db.refresh(brands_edited_record)

        brands_edited_record = (
            brands_edited_record.to_dict()
            if hasattr(brands_edited_record, "to_dict")
            else vars(brands_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_edited_record": brands_edited_record},
    }
    return res


async def delete_brands_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Brands)
    query = query.filter(and_(models.Brands.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        brands_deleted = record_to_delete.to_dict()
    else:
        brands_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brands_deleted": brands_deleted},
    }
    return res


async def get_content_pieces(request: Request, db: Session):

    query = db.query(models.ContentPieces)

    content_pieces_all = query.all()
    content_pieces_all = (
        [new_data.to_dict() for new_data in content_pieces_all]
        if content_pieces_all
        else content_pieces_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_pieces_all": content_pieces_all},
    }
    return res


async def get_content_pieces_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.ContentPieces)
    query = query.filter(and_(models.ContentPieces.id == id))

    content_pieces_one = query.first()

    content_pieces_one = (
        (
            content_pieces_one.to_dict()
            if hasattr(content_pieces_one, "to_dict")
            else vars(content_pieces_one)
        )
        if content_pieces_one
        else content_pieces_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_pieces_one": content_pieces_one},
    }
    return res


async def post_content_pieces(
    request: Request,
    db: Session,
    raw_data: schemas.PostContentPieces,
):
    campaign_id: Union[int, float] = raw_data.campaign_id
    platform: str = raw_data.platform
    scheduled_dt: str = convert_to_datetime(raw_data.scheduled_dt)
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "platform": platform,
        "campaign_id": campaign_id,
        "is_published": is_published,
        "scheduled_dt": scheduled_dt,
        "created_at_dt": created_at_dt,
    }
    new_content_pieces = models.ContentPieces(**record_to_be_added)
    db.add(new_content_pieces)
    db.commit()
    # db.refresh(new_content_pieces)
    content_pieces_inserted_record = new_content_pieces.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_pieces_inserted_record": content_pieces_inserted_record},
    }
    return res


async def put_content_pieces_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContentPiecesId,
):
    id: Union[int, float] = raw_data.id
    campaign_id: Union[int, float] = raw_data.campaign_id
    platform: str = raw_data.platform
    scheduled_dt: str = convert_to_datetime(raw_data.scheduled_dt)
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ContentPieces)
    query = query.filter(and_(models.ContentPieces.id == id))
    content_pieces_edited_record = query.first()

    if content_pieces_edited_record:
        for key, value in {
            "id": id,
            "platform": platform,
            "campaign_id": campaign_id,
            "is_published": is_published,
            "scheduled_dt": scheduled_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(content_pieces_edited_record, key, value)

        db.commit()

        # db.refresh(content_pieces_edited_record)

        content_pieces_edited_record = (
            content_pieces_edited_record.to_dict()
            if hasattr(content_pieces_edited_record, "to_dict")
            else vars(content_pieces_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_pieces_edited_record": content_pieces_edited_record},
    }
    return res


async def delete_content_pieces_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.ContentPieces)
    query = query.filter(and_(models.ContentPieces.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        content_pieces_deleted = record_to_delete.to_dict()
    else:
        content_pieces_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_pieces_deleted": content_pieces_deleted},
    }
    return res


async def get_revenue_records(request: Request, db: Session):

    query = db.query(models.RevenueRecords)

    revenue_records_all = query.all()
    revenue_records_all = (
        [new_data.to_dict() for new_data in revenue_records_all]
        if revenue_records_all
        else revenue_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"revenue_records_all": revenue_records_all},
    }
    return res


async def get_revenue_records_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.RevenueRecords)
    query = query.filter(and_(models.RevenueRecords.id == id))

    revenue_records_one = query.first()

    revenue_records_one = (
        (
            revenue_records_one.to_dict()
            if hasattr(revenue_records_one, "to_dict")
            else vars(revenue_records_one)
        )
        if revenue_records_one
        else revenue_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"revenue_records_one": revenue_records_one},
    }
    return res


async def post_revenue_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostRevenueRecords,
):
    campaign_id: Union[int, float] = raw_data.campaign_id
    amount: float = raw_data.amount
    source_type: str = raw_data.source_type
    entry_dt: str = convert_to_datetime(raw_data.entry_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "entry_dt": entry_dt,
        "campaign_id": campaign_id,
        "source_type": source_type,
        "created_at_dt": created_at_dt,
    }
    new_revenue_records = models.RevenueRecords(**record_to_be_added)
    db.add(new_revenue_records)
    db.commit()
    # db.refresh(new_revenue_records)
    revenue_records_inserted_record = new_revenue_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"revenue_records_inserted_record": revenue_records_inserted_record},
    }
    return res


async def put_revenue_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRevenueRecordsId,
):
    id: Union[int, float] = raw_data.id
    campaign_id: Union[int, float] = raw_data.campaign_id
    amount: float = raw_data.amount
    source_type: str = raw_data.source_type
    entry_dt: str = convert_to_datetime(raw_data.entry_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RevenueRecords)
    query = query.filter(and_(models.RevenueRecords.id == id))
    revenue_records_edited_record = query.first()

    if revenue_records_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "entry_dt": entry_dt,
            "campaign_id": campaign_id,
            "source_type": source_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(revenue_records_edited_record, key, value)

        db.commit()

        # db.refresh(revenue_records_edited_record)

        revenue_records_edited_record = (
            revenue_records_edited_record.to_dict()
            if hasattr(revenue_records_edited_record, "to_dict")
            else vars(revenue_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"revenue_records_edited_record": revenue_records_edited_record},
    }
    return res


async def delete_revenue_records_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.RevenueRecords)
    query = query.filter(and_(models.RevenueRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        revenue_records_deleted = record_to_delete.to_dict()
    else:
        revenue_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"revenue_records_deleted": revenue_records_deleted},
    }
    return res


async def get_users(request: Request, db: Session):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    # db.refresh(new_users)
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
    id: Union[int, float] = raw_data.id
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

        # db.refresh(users_edited_record)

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


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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
