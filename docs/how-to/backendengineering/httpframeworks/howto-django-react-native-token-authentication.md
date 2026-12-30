---
title: Implement Django and React Native Token Authentication
diataxis: How-to Guide
domain: backend-engineering
topic: http-frameworks
source: DEV.to Tech News
source_url: https://dev.to/concentrationcode/setting-up-token-authentication-in-react-native-and-django-1n13
date: '2026-12-29'
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- how-to
---
# Implement Django and React Native Token Authentication

For a mobile client calling a Django REST Framework API, DRF `TokenAuthentication` provides a stateless `Authorization: Token <token>` header flow. It still requires secure token storage, rotation, revocation, and an expiration/refresh design.

## Configure DRF

Install Django REST Framework in the Python environment and enable the token app:

```bash
pip install django djangorestframework
```

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework.authentication.TokenAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}
```

Run the Django migrations so the token table is created:

```bash
python manage.py migrate
```

## Create a login endpoint

The login view must explicitly allow unauthenticated access; otherwise the global `IsAuthenticated` permission blocks it before credentials are checked. With Django's default user model, authenticate with `username` rather than `email`.

```python
from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)


class LoginView(GenericAPIView):
    serializer_class = LoginSerializer
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request=request, **serializer.validated_data)
        if user is None:
            return Response(
                {"detail": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})
```

The article uses a custom email backend and also calls Django's session `login()`. For a token-only mobile API, session login is unnecessary; use the authentication backend your project actually defines.

## Send the token from React Native

Install Expo SecureStore with `npx expo install expo-secure-store`. An Axios request interceptor can then read the token from secure storage and add the header to every API call:

```ts
import axios, { AxiosInstance, InternalAxiosRequestConfig } from "axios";
import * as SecureStore from "expo-secure-store";

const ensureToken = async (config: InternalAxiosRequestConfig) => {
  const token = await SecureStore.getItemAsync("api_token");
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
};

export const addInterceptors = (instance: AxiosInstance) => {
  instance.interceptors.request.use(ensureToken);
  return instance;
};
```

Store the token in platform secure storage such as Expo SecureStore, iOS Keychain, or Android Keystore. Do not leave the only copy in Redux state or ordinary AsyncStorage. Handle 401 responses by clearing the token and starting reauthentication.

DRF's basic authtoken model has no built-in expiration field. Add token expiry, rotation, revocation, and refresh logic for production; otherwise a stolen long-lived token remains valid until manually deleted.

## References

- [DEV.to article: React Native and Django token authentication](https://dev.to/concentrationcode/setting-up-token-authentication-in-react-native-and-django-1n13)
- [DRF TokenAuthentication documentation](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)
- [Expo SecureStore documentation](https://docs.expo.dev/versions/latest/sdk/securestore/)
