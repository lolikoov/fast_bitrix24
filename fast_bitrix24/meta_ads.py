"""Client for Meta (Facebook) Ads Marketing API."""

import asyncio
import os
from typing import Optional

import aiohttp

META_API_VERSION = "v19.0"
META_API_BASE = f"https://graph.facebook.com/{META_API_VERSION}"


class MetaAdsAsync:
    """Async client for Meta Ads Marketing API.

    Usage:
        import os
        os.environ["META_ADS_ACCESS_TOKEN"] = "<your token>"

        from fast_bitrix24.meta_ads import MetaAdsAsync

        meta = MetaAdsAsync()
        accounts = await meta.get_ad_accounts()
    """

    def __init__(
        self,
        access_token: Optional[str] = None,
        client: Optional[aiohttp.ClientSession] = None,
    ):
        """
        Parameters:
        - `access_token` - Meta Ads access token. If not provided, reads from
          the environment variable META_ADS_ACCESS_TOKEN.
        - `client` - optional aiohttp.ClientSession to reuse.
        """
        self.access_token = access_token or os.environ.get("META_ADS_ACCESS_TOKEN")
        if not self.access_token:
            raise ValueError(
                "Meta Ads access token is required. "
                "Pass it directly or set META_ADS_ACCESS_TOKEN env var."
            )
        self._client = client

    async def _get(self, path: str, params: Optional[dict] = None) -> dict:
        """Make a GET request to the Meta Graph API."""
        url = f"{META_API_BASE}/{path.lstrip('/')}"
        query = {"access_token": self.access_token}
        if params:
            query.update(params)

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=query) as resp:
                data = await resp.json()
                if "error" in data:
                    err = data["error"]
                    raise RuntimeError(
                        f"Meta API error {err.get('code')}: {err.get('message')}"
                    )
                return data

    async def get_ad_accounts(self) -> list:
        """Return all ad accounts accessible by the token."""
        data = await self._get(
            "me/adaccounts",
            {"fields": "id,name,account_status,currency,timezone_name"},
        )
        return data.get("data", [])

    async def get_campaigns(
        self, ad_account_id: str, params: Optional[dict] = None
    ) -> list:
        """Return all campaigns for an ad account.

        Parameters:
        - `ad_account_id` - account ID in the form 'act_XXXXXXXX'
        - `params` - extra Graph API fields/filters
        """
        account_id = (
            ad_account_id
            if ad_account_id.startswith("act_")
            else f"act_{ad_account_id}"
        )
        query = {"fields": "id,name,status,objective,daily_budget,lifetime_budget"}
        if params:
            query.update(params)
        data = await self._get(f"{account_id}/campaigns", query)
        return data.get("data", [])

    async def get_adsets(
        self, ad_account_id: str, params: Optional[dict] = None
    ) -> list:
        """Return all ad sets for an ad account."""
        account_id = (
            ad_account_id
            if ad_account_id.startswith("act_")
            else f"act_{ad_account_id}"
        )
        query = {"fields": "id,name,status,campaign_id,daily_budget,billing_event"}
        if params:
            query.update(params)
        data = await self._get(f"{account_id}/adsets", query)
        return data.get("data", [])

    async def get_ads(
        self, ad_account_id: str, params: Optional[dict] = None
    ) -> list:
        """Return all ads for an ad account."""
        account_id = (
            ad_account_id
            if ad_account_id.startswith("act_")
            else f"act_{ad_account_id}"
        )
        query = {"fields": "id,name,status,adset_id,campaign_id"}
        if params:
            query.update(params)
        data = await self._get(f"{account_id}/ads", query)
        return data.get("data", [])

    async def get_insights(
        self,
        ad_account_id: str,
        params: Optional[dict] = None,
    ) -> list:
        """Return insights (statistics) for an ad account.

        Parameters:
        - `ad_account_id` - account ID in the form 'act_XXXXXXXX'
        - `params` - Graph API parameters such as:
            - `date_preset`: 'today', 'yesterday', 'last_7d', 'last_30d', etc.
            - `time_range`: {'since': 'YYYY-MM-DD', 'until': 'YYYY-MM-DD'}
            - `fields`: comma-separated list of metric fields
            - `level`: 'account', 'campaign', 'adset', 'ad'
        """
        account_id = (
            ad_account_id
            if ad_account_id.startswith("act_")
            else f"act_{ad_account_id}"
        )
        query = {
            "fields": "impressions,clicks,spend,reach,cpc,ctr,cpm",
            "date_preset": "last_30d",
            "level": "campaign",
        }
        if params:
            query.update(params)
        data = await self._get(f"{account_id}/insights", query)
        return data.get("data", [])


class MetaAds:
    """Synchronous wrapper around MetaAdsAsync.

    Usage:
        import os
        os.environ["META_ADS_ACCESS_TOKEN"] = "<your token>"

        from fast_bitrix24.meta_ads import MetaAds

        meta = MetaAds()
        accounts = meta.get_ad_accounts()
    """

    def __init__(
        self,
        access_token: Optional[str] = None,
        client: Optional[aiohttp.ClientSession] = None,
    ):
        self._async = MetaAdsAsync(access_token=access_token, client=client)

    def _run(self, coro):
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            asyncio.set_event_loop(asyncio.new_event_loop())
            loop = asyncio.get_event_loop()
        return loop.run_until_complete(coro)

    def get_ad_accounts(self) -> list:
        return self._run(self._async.get_ad_accounts())

    def get_campaigns(self, ad_account_id: str, params: Optional[dict] = None) -> list:
        return self._run(self._async.get_campaigns(ad_account_id, params))

    def get_adsets(self, ad_account_id: str, params: Optional[dict] = None) -> list:
        return self._run(self._async.get_adsets(ad_account_id, params))

    def get_ads(self, ad_account_id: str, params: Optional[dict] = None) -> list:
        return self._run(self._async.get_ads(ad_account_id, params))

    def get_insights(
        self, ad_account_id: str, params: Optional[dict] = None
    ) -> list:
        return self._run(self._async.get_insights(ad_account_id, params))
