# Technical Stack

## Backend

- Python

## Frontend

- React

## Deployment

- Hosted on vercel

## Data Management

- JSON file storage; separate for dev, test, prod.

- Python tests for verification.

### API 

Coordinate References systems can be sourced from [here](https://hwc-backend-server.vercel.app/CRS) or [here](assets/Indiana%20CRS.json), where it returns an array of objects with a schema that matches the one below

```
{
    name: "NAD27 / Indiana West",
    unit: "US survey foot",
    proj4: "+proj=tmerc +lat_0=37.5 +lon_0=-87.0833333333333 +k=0.999966667 +x_0=1…",
    EPSG: 2677
}
```

## Styling

- Assets
  - [Favicon](/assets/HWC%20Angle%20Logo%2016px.png)
  - [Dark Logo](/assets/HWC%20Logo_4c.png)
  - [White Logo](/assets/HWC%20Logo_4b.png)

- Color Palette
  - **#EE2F27**
  - **#292C30**
  - **#6C6864**
  - **#DDD4CC**

- Fonts
  - Neuzit Grotesk
  - Poppins

**Purpose:** Locks AI to a consistent tech stack, preventing unwanted deviations

### Credits and Acknowledgment

- Matthew Berman (original stack design)