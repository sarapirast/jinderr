import os
import hashlib
from datetime import datetime, timezone
from typing import Optional, Dict, Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError


class UserService:
    def __init__(self, table_name: Optional[str] = None, region: Optional[str] = None):
        #  real DynamoDB table and region
        self.table_name = table_name or os.environ.get("JINDER_USERS_TABLE", "JinderUsers")
        self.region = region or os.environ.get("AWS_REGION", "us-east-1")

        dynamodb = boto3.resource("dynamodb", region_name=self.region)
        self.table = dynamodb.Table(self.table_name)


    # helpers 
    def _normalize_email(self, email: str) -> str:
        return email.strip().lower()

    def _hash_password(self, password: str) -> str:
        """
        sha256 hash for demo purposes
        later replace with  bcrypt/argon2 
        """
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    # public method

    def get_user(self, email: str) -> Optional[Dict[str, Any]]:
        email = self._normalize_email(email)
        try:
            resp = self.table.get_item(Key={"email": email})
            return resp.get("Item")
        except (BotoCoreError, ClientError) as e:
            print(f"[UserService] get_user error: {e}")
            return None

    def create_user(
        self,
        email: str,
        password: str,
        default_title: Optional[str] = None,
        default_location: Optional[str] = None,
        remote_pref: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        creates new user. Raises ValueError if user already exists
        """
        email = self._normalize_email(email)
        existing = self.get_user(email)
        if existing:
            raise ValueError("User already exists")

        password_hash = self._hash_password(password)
        now = self._now_iso()

        item: Dict[str, Any] = {
            "email": email,
            "password_hash": password_hash,
            "created_at": now,
            "updated_at": now,
        }

        if default_title:
            item["default_title"] = default_title
        if default_location:
            item["default_location"] = default_location
        if remote_pref:
            item["remote_pref"] = remote_pref

        try:
            self.table.put_item(Item=item)
        except (BotoCoreError, ClientError) as e:
            raise RuntimeError(f"Failed to create user: {e}")

        # donot return password
        item_copy = dict(item)
        item_copy.pop("password_hash", None)
        return item_copy

    def check_credentials(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """
        returns user if credentials are valid
        """
        email = self._normalize_email(email)
        user = self.get_user(email)
        if not user:
            return None

        expected_hash = user.get("password_hash")
        if not expected_hash:
            return None

        if self._hash_password(password) != expected_hash:
            return None

        # password_hash before returning
        user_copy = dict(user)
        user_copy.pop("password_hash", None)
        return user_copy

    def update_preferences(
        self,
        email: str,
        default_title: Optional[str] = None,
        default_location: Optional[str] = None,
        remote_pref: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        update user preferences. returns updated item / None if user not found
        """
        email = self._normalize_email(email)
        user = self.get_user(email)
        if not user:
            return None

        update_expr_parts = []
        expr_values: Dict[str, Any] = {":updated_at": self._now_iso()}
        expr_names: Dict[str, str] = {}

        # update updated_at
        update_expr_parts.append("#u = :updated_at")
        expr_names["#u"] = "updated_at"

        if default_title is not None:
            update_expr_parts.append("#t = :title")
            expr_names["#t"] = "default_title"
            expr_values[":title"] = default_title

        if default_location is not None:
            update_expr_parts.append("#l = :loc")
            expr_names["#l"] = "default_location"
            expr_values[":loc"] = default_location

        if remote_pref is not None:
            update_expr_parts.append("#r = :rem")
            expr_names["#r"] = "remote_pref"
            expr_values[":rem"] = remote_pref

        update_expr = "SET " + ", ".join(update_expr_parts)

        try:
            resp = self.table.update_item(
                Key={"email": email},
                UpdateExpression=update_expr,
                ExpressionAttributeNames=expr_names,
                ExpressionAttributeValues=expr_values,
                ReturnValues="ALL_NEW",
            )
        except (BotoCoreError, ClientError) as e:
            print(f"[UserService] update_preferences error: {e}")
            return None

        item = resp.get("Attributes", {})
        item.pop("password_hash", None)
        return item