---
title: How to Preserve User Resource Labels with the OpenTelemetry AWS Lambda Detector
diataxis: How-to Guide
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/aeirx/same-fix-two-languages-the-obvious-line-was-the-wrong-one-i11
date: 2026-12-28
keywords:
- knowledge-base
- observability
- developer-tools-practices
- how-to
---
# How to Preserve User Resource Labels with the OpenTelemetry AWS Lambda Detector

OpenTelemetry's AWS Lambda resource detector can populate Lambda labels automatically, but merge order determines whether a user-supplied `faas.name` survives.

## Python

Enable the experimental detector with an environment variable:

```bash
export OTEL_EXPERIMENTAL_RESOURCE_DETECTORS="aws_lambda"
```

Append `aws_lambda` to an existing detector list rather than replacing other detectors. If `OTEL_RESOURCE_ATTRIBUTES` already sets `faas.name=my-own-name`, the detector must not overwrite that explicit value.

## Ruby

Do not assign the detected resource directly when it can collide with defaults. The corrected pattern merges the detected resource first and the defaults second; in this Ruby API, the second value wins on duplicate keys:

```ruby
lambda_resource = OpenTelemetry::Resource::Detector::AWS.detect([:lambda])
defaults = OpenTelemetry::SDK::Resources::Resource.default

OpenTelemetry::SDK.configure do |c|
  c.resource = lambda_resource.merge(defaults)
end
```

Thus explicit `OTEL_RESOURCE_ATTRIBUTES` values such as `faas.name=my-own-name` remain authoritative, while the detector can still fill missing labels such as region and version. The contrary order `defaults.merge(detected)` lets the detected `checkout` name overwrite the user's label.

Install the detector packages with:

```bash
gem install opentelemetry-sdk:1.14.0 opentelemetry-resource-detector-aws:0.7.0
```

## Test the merge order

A focused Minitest should fake the Lambda environment and assert both the explicit name and detector-provided version:

```ruby
require "minitest/autorun"
require "opentelemetry-sdk"
require "opentelemetry/resource/detector"

class MergeOrderTest < Minitest::Test
  def test_user_label_beats_detected_label
    ENV.update(
      "AWS_LAMBDA_FUNCTION_NAME" => "checkout",
      "AWS_LAMBDA_FUNCTION_VERSION" => "$LATEST",
      "OTEL_RESOURCE_ATTRIBUTES" => "faas.name=my-own-name",
      "OTEL_TRACES_EXPORTER" => "none"
    )

    detected = OpenTelemetry::Resource::Detector::AWS.detect([:lambda])
    defaults = OpenTelemetry::SDK::Resources::Resource.default
    OpenTelemetry::SDK.configure do |c|
      c.resource = detected.merge(defaults)
    end

    labels = OpenTelemetry.tracer_provider.resource.attribute_enumerator.to_h
    assert_equal "my-own-name", labels["faas.name"]
    assert_equal "$LATEST", labels["faas.version"]
  end
end
```

The detector implementations also differ: Python may omit account ID where Ruby can find it, and behavior outside Lambda differs. Test each language rather than assuming equivalent coverage.

## References

- [Same Fix, Two Languages: The Obvious Line Was the Wrong One](https://dev.to/aeirx/same-fix-two-languages-the-obvious-line-was-the-wrong-one-i11)
- [Python detector PR #2947](https://github.com/open-telemetry/opentelemetry-lambda/pull/2947)
- [Ruby detector PR #2952](https://github.com/open-telemetry/opentelemetry-lambda/pull/2952)
