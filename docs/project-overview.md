# Project Overview

## Project Purpose

AGRIPrice AI is an AI-powered dynamic pricing and selling-time recommendation system for farmers selling perishable agricultural products. It helps farmers decide **when**, **where**, and **at what price** to sell their produce to maximize revenue and reduce spoilage losses.

## Target Users

- **Farmers** selling perishable agricultural products directly or through markets
- **Agricultural cooperatives** managing produce for multiple farmers
- **Future stakeholders** such as market administrators and supply-chain partners

## Core Problem

Perishable agricultural products lose value quickly. Farmers face:

- Unpredictable market prices
- Weather-driven supply and demand shifts
- Limited visibility into nearby market conditions
- Spoilage risk when holding produce too long
- Difficulty choosing optimal selling time, price, and market

Without data-driven guidance, farmers often sell too early, too late, or at suboptimal prices — reducing income and increasing waste.

## Proposed Solution

AGRIPrice AI combines:

1. **Market, weather, and location data** — External signals about conditions and nearby markets
2. **Farmer-provided crop information** — Produce type, quantity, harvest date, and storage context
3. **ML predictions** — Price, demand, freshness, and spoilage risk forecasts (trained in Google Colab)
4. **Optimization engine** — Uses predictions (not another ML model) to recommend price, selling time, and market

**Core principle:** ML models **predict**. The optimization engine **decides**.

## Major System Capabilities (Planned)

- Collect agricultural market price data
- Collect weather data
- Accept farmer crop and produce information
- Predict future market prices
- Predict demand
- Estimate freshness and spoilage risk
- Optimize selling price
- Recommend best selling time and market
- Estimate expected revenue and profit
- Provide confidence scores and explanations for recommendations

## Current Status

This repository contains the **project foundation** only: frontend, backend API shell, PostgreSQL infrastructure, and documentation. Feature development (auth, APIs, ML inference, optimization) will follow in later phases.
