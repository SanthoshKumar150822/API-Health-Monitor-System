# Route Table Association Fix Guide

## Problem
Private subnets are associated with the default route table instead of the custom private route table.

## Root Cause
The issue occurs when:
1. Terraform state is out of sync with AWS resources
2. Manual changes were made in AWS Console
3. Route table associations were not created with explicit dependencies

## Solution Applied

### Changes Made

**1. Separated NAT Gateway Route** (`terraform/modules/networking/main.tf`)
- Split the route into a separate `aws_route` resource
- Added explicit dependency on NAT Gateway
- This ensures the route is created AFTER the NAT Gateway is ready

**2. Added Explicit Dependencies** 
- Added `depends_on` to route table associations
- Ensures proper creation order: Route Table → Subnets → Associations

**3. Added Verification Outputs** (`terraform/modules/networking/outputs.tf`)
- Added outputs for route table IDs
- Added NAT Gateway ID output
- Helps verify configuration after deployment

## How to Fix Your Existing Infrastructure

### Option 1: Terraform Refresh and Apply (Recommended)

```bash
cd terraform

# Step 1: Refresh Terraform state to match AWS reality
terraform refresh -var-file=terraform.tfvars

# Step 2: Check what changes Terraform will make
terraform plan -var-file=terraform.tfvars

# Step 3: Apply the fixes
terraform apply -var-file=terraform.tfvars -auto-approve

# Step 4: Verify the outputs
terraform output
```

### Option 2: Targeted Resource Recreation

If Option 1 doesn't fix it, recreate the route table associations:

```bash
cd terraform

# Step 1: Taint the private route table associations
terraform taint 'module.networking.aws_route_table_association.private[0]'
terraform taint 'module.networking.aws_route_table_association.private[1]'

# Step 2: Apply to recreate them
terraform apply -var-file=terraform.tfvars -auto-approve
```

### Option 3: Manual AWS Console Fix (Quick Fix)

If you need an immediate fix without Terraform:

1. Go to AWS Console → VPC → Route Tables
2. Find your private route table: `api-health-monitor-private-rt`
3. Go to "Subnet Associations" tab
4. Click "Edit subnet associations"
5. Select your 2 private subnets:
   - `api-health-monitor-private-0`
   - `api-health-monitor-private-1`
6. Click "Save associations"

**Note**: After manual fix, run `terraform refresh` to sync state.

### Option 4: Full Infrastructure Rebuild (Nuclear Option)

If nothing else works:

```bash
cd terraform

# Step 1: Destroy everything
terraform destroy -var-file=terraform.tfvars -auto-approve

# Step 2: Wait 5 minutes for AWS cleanup

# Step 3: Deploy fresh infrastructure
terraform apply -var-file=terraform.tfvars -auto-approve
```

## Verification Steps

### 1. Check Terraform Outputs

```bash
terraform output
```

Expected output should include:
```
private_route_table_id = "rtb-xxxxxxxxxxxxx"
public_route_table_id = "rtb-yyyyyyyyyyy"
nat_gateway_id = "nat-zzzzzzzzzzz"
```

### 2. Verify in AWS Console

**Check Route Tables:**
1. Go to VPC → Route Tables
2. Find `api-health-monitor-private-rt`
3. Check "Subnet Associations" tab
4. Should show 2 private subnets associated

**Check Routes:**
1. Click on `api-health-monitor-private-rt`
2. Go to "Routes" tab
3. Should see:
   - `10.0.0.0/16` → `local`
   - `0.0.0.0/0` → `nat-xxxxx` (NAT Gateway)

### 3. Verify Using AWS CLI

```bash
# Get private route table ID
PRIVATE_RT_ID=$(terraform output -raw private_route_table_id)

# Check associated subnets
aws ec2 describe-route-tables --route-table-ids $PRIVATE_RT_ID --query 'RouteTables[0].Associations[*].SubnetId' --output table

# Should show 2 subnet IDs
```

### 4. Test Connectivity

**Test that EC2 instances in private subnets can reach the internet via NAT:**

```bash
# SSH into an EC2 instance (via bastion or Session Manager)
# Then test internet connectivity:
curl -I https://www.google.com

# Should return: HTTP/2 200
```

## Understanding the Fix

### Before (Problematic)
```
Private Subnets → Default Route Table → No Internet Access
```

### After (Fixed)
```
Private Subnets → Custom Private Route Table → NAT Gateway → Internet Gateway → Internet
```

### Route Table Structure

**Public Route Table:**
- `10.0.0.0/16` → local (VPC internal traffic)
- `0.0.0.0/0` → Internet Gateway (direct internet access)

**Private Route Table:**
- `10.0.0.0/16` → local (VPC internal traffic)
- `0.0.0.0/0` → NAT Gateway (internet via NAT)

## Why This Matters

### Without Proper Route Table Association:

❌ EC2 instances in private subnets can't reach the internet  
❌ Can't download Docker images  
❌ Can't install system updates  
❌ Can't connect to external APIs  
❌ RDS can't download patches  

### With Proper Route Table Association:

✅ EC2 instances can reach internet via NAT Gateway  
✅ Can pull Docker images from Docker Hub  
✅ Can install system updates  
✅ Can make outbound API calls  
✅ RDS can download patches  
✅ Still protected from inbound internet traffic  

## Common Issues and Solutions

### Issue 1: "Route already exists"
**Solution**: Delete the route manually or use `terraform taint` on the route resource.

### Issue 2: "Subnet already associated with another route table"
**Solution**: 
```bash
# Find the association ID
aws ec2 describe-route-tables --filters "Name=association.subnet-id,Values=subnet-xxxxx"

# Disassociate it
aws ec2 disassociate-route-table --association-id rtbassoc-xxxxx

# Then run terraform apply
```

### Issue 3: NAT Gateway not working
**Solution**:
```bash
# Check NAT Gateway state
aws ec2 describe-nat-gateways --nat-gateway-ids nat-xxxxx

# Should show State: "available"
# If "pending" or "failed", may need to recreate
```

### Issue 4: Terraform state drift
**Solution**:
```bash
# Import the actual associations
terraform import 'module.networking.aws_route_table_association.private[0]' rtbassoc-xxxxx
terraform import 'module.networking.aws_route_table_association.private[1]' rtbassoc-yyyyy
```

## Best Practices Going Forward

1. **Never manually modify AWS resources** managed by Terraform
2. **Always use `terraform plan`** before `terraform apply`
3. **Keep Terraform state in sync** with `terraform refresh`
4. **Use explicit dependencies** for critical resources
5. **Add outputs** for important resource IDs
6. **Document infrastructure changes** in version control

## Testing After Fix

### Test 1: EC2 Internet Connectivity
```bash
# SSH into EC2 instance in private subnet
# Test outbound connectivity
curl -I https://api.github.com
# Should return: HTTP/2 200
```

### Test 2: Docker Pull
```bash
# On EC2 instance
docker pull nginx:latest
# Should successfully download
```

### Test 3: RDS Connectivity from EC2
```bash
# On EC2 instance
psql -h <RDS_ENDPOINT> -U postgres -d appdb
# Should connect successfully
```

### Test 4: Application Health Check
```bash
# Get ALB DNS
ALB_DNS=$(terraform output -raw alb_dns_name)

# Test application
curl http://$ALB_DNS/healthz
# Should return: {"status":"healthy"}
```

## Monitoring Route Table Health

### CloudWatch Alarms (Optional)
Create alarms for:
- NAT Gateway bytes processed
- NAT Gateway packets dropped
- NAT Gateway connection count

### Regular Checks
```bash
# Weekly verification script
#!/bin/bash
PRIVATE_RT_ID=$(terraform output -raw private_route_table_id)
SUBNET_COUNT=$(aws ec2 describe-route-tables --route-table-ids $PRIVATE_RT_ID --query 'length(RouteTables[0].Associations)' --output text)

if [ "$SUBNET_COUNT" -ne 2 ]; then
    echo "⚠️  WARNING: Private route table has $SUBNET_COUNT associations, expected 2"
    exit 1
else
    echo "✅ Route table associations are correct"
fi
```

## Additional Resources

- [AWS VPC Route Tables Documentation](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Route_Tables.html)
- [Terraform AWS VPC Module](https://registry.terraform.io/modules/terraform-aws-modules/vpc/aws/latest)
- [NAT Gateway Troubleshooting](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)

## Support

If issues persist after following this guide:

1. Check Terraform state: `terraform show`
2. Check AWS Console for manual changes
3. Review CloudWatch logs for errors
4. Check VPC Flow Logs for traffic patterns

---

**Last Updated**: 2024-02-07  
**Terraform Version**: 1.5+  
**AWS Provider Version**: 5.x
