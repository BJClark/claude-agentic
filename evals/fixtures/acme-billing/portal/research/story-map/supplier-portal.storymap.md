# Story map: Supplier portal

## Users

- **Supplier**: waits for a Purchase Request to be approved before shipping

### Activity: Follow a request — Supplier

#### Step: See the status

- Supplier sees the status of a Purchase Request `[R1]` `[good]`
- Supplier sees the reason when it was rejected `[R1]` `[good]`
- Supplier gets an email when the status changes `[R2]` `[better]`
- The link has expired: Supplier asks for a new one `[R1]` `[recover]`

## Releases

- **R1**: suppliers stop calling to ask for the status
- **R2**: suppliers no longer have to look
