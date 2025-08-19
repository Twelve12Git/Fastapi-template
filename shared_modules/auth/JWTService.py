from uuid import UUID, uuid4
from datetime import datetime, timedelta
from jose import JWTError, ExpiredSignatureError
from jose.jwt import decode, encode
import json

from auth.types import Role,  JWTPair, JWTPayload, TokenType

class JWTService:
    def __init__(
                self,
                public_key: str,
                secret_key: str | None = None,
                access_token_lifetime: int = 900,
                refresh_token_lifetime: int = 1296000
            ):
        self.public_key = public_key
        self.secret_key = secret_key
        self.access_token_lifetime = access_token_lifetime
        self.refresh_token_lifetime = refresh_token_lifetime
        super().__init__()

    def create_jwt_pair(self, sub: UUID, roles: list[Role]) -> JWTPair:
        """:raises ValueError: If wrong payload args (depends on self.encode_token method)
        :raises pydantic.ValidationError: If payload validation failed
        """
        acess_token_payload = JWTPayload(
            sub=sub,
            roles=roles,
            type=TokenType.access,
            jti=uuid4(),
            exp=int((datetime.now()+timedelta(seconds=self.access_token_lifetime)).timestamp())
        )
        refresh_token_payload = JWTPayload(
            sub=sub,
            roles=roles,
            type=TokenType.refresh,
            jti=uuid4(),
            exp=int((datetime.now()+timedelta(seconds=self.refresh_token_lifetime)).timestamp())
        )
        try:
            return JWTPair(
                access=self.encode_token(acess_token_payload),
                refresh=self.encode_token(refresh_token_payload)
            )
        except JWTError as e:
            raise ValueError("JWT encoding failed.", e.args)

    def refresh_jwt_pair(self, refresh_token: str) -> JWTPair:
        """:raises ValueError: If invalid refresh token."""
        try:
            payload = self.decode_token(refresh_token)
            assert payload.type == TokenType.refresh, ValueError("Wrong token type.")
        except ExpiredSignatureError:
            raise ValueError("Invalid refresh token signature or token expired.")
        except:
            raise ValueError("Invalid refresh token.")
        return self.create_jwt_pair(sub=payload.sub, roles=payload.roles)

    def encode_token(self, payload: JWTPayload) -> str:
        """:raises jose.JWTError: If encoding failed."""
        return encode(
                json.loads(payload.model_dump_json()), # uuid validate bypass
                self.secret_key,
                algorithm = "RS256"
            )

    def decode_token(self, token: str) -> JWTPayload:
        """:raises jose.JWTError: If token invalid.
        :raises jose.ExpiredSignatureError: If token expired or wrong signature."""
        payload = JWTPayload.model_validate(
            decode(
                token,
                key=self.public_key,
                algorithms=["RS256"],
                options={
                    'verify_aud': False,
                    'verify_iss': False,
                    'verify_at_hash': False,
                    'require_iat': True,
                    'require_exp': True,
                    'require_nbf': True,
                    'require_sub': True,
                    'require_jti': True
                }
            )
        )
        return payload

    def is_token_valid(self, token: str) -> bool:
        try:
            self.decode_token(token)
        except:
            return False
        return True
