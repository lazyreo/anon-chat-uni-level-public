#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File: __init__.py
Author: Maria Kevin
Created: 2025-12-13
Description: Brief description
"""

__author__ = "Maria Kevin"
__version__ = "0.1.0"


from .admin import (
    AdminRepository,
    admin_repository,
)
from .chat import (
    ChatRepository,
    chat_repository,
)
from .email_profile import (
    EmailProfileRepository,
    ProfileFields,
    email_profile_repository,
)
from .log import (
    LogTopicRepository,
    log_topic_repository,
)
from .school_domain import (
    SchoolDomainRepository,
    school_domain_repository,
)
from .settings import (
    BotSettingsRepository,
    bot_settings_repository,
)
from .user import (
    UserRepository,
    user_repository,
)
from .verification import (
    VerificationRepository,
    verification_repository,
)

__all__ = [
    "AdminRepository",
    "BotSettingsRepository",
    "ChatRepository",
    "EmailProfileRepository",
    "LogTopicRepository",
    "ProfileFields",
    "SchoolDomainRepository",
    "UserRepository",
    "VerificationRepository",
    "admin_repository",
    "bot_settings_repository",
    "chat_repository",
    "email_profile_repository",
    "log_topic_repository",
    "school_domain_repository",
    "user_repository",
    "verification_repository",
]
