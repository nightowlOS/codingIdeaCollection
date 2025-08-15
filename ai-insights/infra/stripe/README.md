# Stripe Setup

This application uses Stripe for handling subscriptions. To get the payment system working, you need to set up a Product and a Price in your Stripe Dashboard.

## 1. Create a Product

1.  Go to the "Products" section in your Stripe Dashboard.
2.  Click "+ Add product".
3.  Give it a name, e.g., "AI Insights Pro Plan".
4.  You can add a description if you like.
5.  Click "Save product".

## 2. Create a Price

1.  After creating the product, you will be prompted to add a price.
2.  Select the "Recurring" pricing model.
3.  Set the price to **€19.00** per month.
4.  Make sure the currency is EUR.
5.  Click "Save price".

## 3. Get the Price ID

1.  After saving the price, you will be taken to the product's detail page.
2.  Under the "Pricing" section, you will see your new price.
3.  Click on the price to view its details.
4.  Copy the **API ID** of the price (it will look like `price_1M...`).

## 4. Update your `.env` file

1.  Open your `.env` file at the root of the project.
2.  Find the `STRIPE_PRO_PRICE_ID` variable.
3.  Paste the Price ID you copied from Stripe.

## 5. Configure Webhooks

1.  Go to the "Developers" -> "Webhooks" section in your Stripe Dashboard.
2.  Click "+ Add endpoint".
3.  For the "Endpoint URL", enter the URL where your backend is publicly accessible, followed by `/webhooks/stripe`. For local testing, you can use the Stripe CLI to forward events: `stripe listen --forward-to localhost:8000/webhooks/stripe`.
4.  For the "Version", select the latest API version.
5.  For the "Events to send", click "Select events" and add the following:
    -   `customer.subscription.created`
    -   `customer.subscription.updated`
    -   `customer.subscription.deleted`
6.  Click "Add endpoint".
7.  After creating the endpoint, you will see a "Signing secret". Click to reveal it.
8.  Copy this secret and paste it into the `STRIPE_WEBHOOK_SECRET` variable in your `.env` file.
