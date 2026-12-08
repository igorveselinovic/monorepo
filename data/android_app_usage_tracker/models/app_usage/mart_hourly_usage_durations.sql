{{ config(materialized='table') }}

with hourly_usage as (
  select
    cast(date_hours.timestamp as text)                                  as usage_hour_timestamp,
    cast(datetime(date_hours.timestamp, 'localtime', 'subsec') as text) as usage_hour_timestamp_local,
    apps.app_name                                                       as app_name,
    apps.app_package_name                                               as app_package_name,
    coalesce(sum(events.usage_event_duration_nanoseconds), 0)           as total_nanoseconds

  from {{ ref('base_date_hours') }} as date_hours

  left join {{ ref('base_apps') }} as apps
  on true

  left join {{ ref('mart_usage_events') }} as events
  on
    apps.app_package_name = events.app_package_name
    and date_hours.date = date(events.usage_event_start_timestamp)
    and date_hours.hour = cast(strftime('%H', events.usage_event_start_timestamp) as integer)

  group by
    date_hours.timestamp,
    apps.app_name,
    apps.app_package_name
)

select
  usage_hour_timestamp,
  usage_hour_timestamp_local,
  cast(
    case strftime('%w', usage_hour_timestamp_local)
      when '0' then 'Sunday'
      when '1' then 'Monday'
      when '2' then 'Tuesday'
      when '3' then 'Wednesday'
      when '4' then 'Thursday'
      when '5' then 'Friday'
      when '6' then 'Saturday'
    end as text
  )                                                                   as usage_day_of_week_local,
  app_name,
  app_package_name,
  cast(total_nanoseconds as int)                                      as total_usage_duration_nanoseconds,
  cast(total_nanoseconds / 1000000 as int)                            as total_usage_duration_milliseconds,
  cast(total_nanoseconds / 1000000000.0 as real)                      as total_usage_duration_seconds,
  cast(total_nanoseconds / 1000000000.0 / 60 as real)                 as total_usage_duration_minutes

from hourly_usage
