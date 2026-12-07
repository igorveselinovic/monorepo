{{ config(materialized='table') }}

select distinct
    cast(json_extract(events.data, '$.app') as text)       as app_name,
    cast(json_extract(events.data, '$.package') as text)   as app_package_name
from
    {{ ref('base_events') }} as events
where
    events.starttime != events.endtime
