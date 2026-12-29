---
title: Diagnose an EC2 Auto Scaling group that does not scale
diataxis: How-to Guide
domain: cloud-infrastructure
topic: aws
source: DEV.to Tech News
source_url: https://dev.to/abdullahbinamin/production-incident-007-traffic-doubled-no-new-instances-launched-33mi
date: '2026-12-29'
keywords:
- knowledge-base
- aws
- cloud-infrastructure
- how-to
---
# Diagnose an EC2 Auto Scaling group that does not scale

When traffic and latency rise while the Auto Scaling group remains at the same capacity, first determine whether desired capacity changed and whether instances reached `InService`. A policy problem and a launch problem require different fixes; raising the maximum size blindly can hide the actual failure.

![Diagram 1 — howto-diagnose-auto-scaling-stalls](howto-diagnose-auto-scaling-stalls-excalidraw-1.svg)

## 1. Separate policy from launch failures

Compare request count and p95 latency with `GroupInServiceInstances`:

- Desired capacity never changed: inspect alarms, policy configuration, ceilings, suspended processes, and scheduled actions.
- Desired capacity increased but instances never became ready: inspect scaling activity history, launch configuration, health checks, and warmup.

An alarm with a five-minute period and three evaluation periods needs 15 minutes of breaching data before it fires. Check the period, evaluation periods, statistic, and missing-data treatment rather than relying on the alarm name.

AWS documentation also notes that missing metric data can put a target-tracking alarm into `INSUFFICIENT_DATA`; Auto Scaling cannot scale until new data points arrive.

## 2. Check the metric and group configuration

`ASGAverageCPUUtilization` averages across instances. A hot instance behind a sticky load balancer can be hidden by the average. CPU is also a lagging signal for I/O-bound services.

For web tiers, consider `ALBRequestCountPerTarget` or a custom saturation metric. AWS requires a `ResourceLabel` for `ALBRequestCountPerTarget`. Raw load-balancer `RequestCount` and `Latency` do not meet target tracking's proportional-utilization requirement.

Inspect:

- Maximum size versus current desired capacity.
- Suspended `Launch` or `AlarmNotification` processes.
- Scheduled actions that may reset desired capacity.
- Target-tracking policy metric, target, and warmup settings.

## 3. Inspect launch activity

```bash
aws autoscaling describe-scaling-activities \
  --auto-scaling-group-name <asg> --max-items 20

aws autoscaling describe-auto-scaling-groups \
  --auto-scaling-group-names <asg> \
  --query 'AutoScalingGroups[0].{Desired:DesiredCapacity,Min:MinSize,Max:MaxSize,Suspended:SuspendedProcesses}'
```

Common failure causes include exhausted subnet IP addresses, `InsufficientInstanceCapacity` in one Availability Zone, a launch template pointing to a deregistered AMI, missing IAM roles or key pairs, and account vCPU quotas.

If instances launch and terminate before serving, compare the ELB health-check grace period with measured boot-to-ready time. Instance warmup also affects target tracking: warming instances are excluded from aggregated instance metrics, and scaling policies react to metrics from instances that are not warming up.

## 4. Prevent recurrence

- Alarm on the sustained gap between desired capacity and `InService` instances.
- Send scaling activity failures to SNS or EventBridge.
- Keep real maximum-size headroom and request vCPU quota before peak traffic.
- Monitor free subnet IP addresses per Availability Zone.
- Test scale-out in staging or with a controlled game day.
- Use scheduled or predictive scaling for predictable peaks instead of relying only on a delayed alarm.

## References

- [Original DEV.to incident walkthrough — Traffic doubled with no new instances](https://dev.to/abdullahbinamin/production-incident-007-traffic-doubled-no-new-instances-launched-33mi)
- [AWS documentation — Target tracking scaling policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)
- [AWS documentation — Monitor Auto Scaling groups and instances](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-instance-monitoring.html)
