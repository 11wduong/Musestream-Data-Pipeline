/*
Create a security group that allows access from anywhere on port 5432
Create an RDS instance that is
Publicly-available
Using the user and password from terraform.tfvars
Connect the RDS instance to the security group
*/

# The Provider Block - Configure the AWS Provider
provider "aws" {
    region = var.AWS_REGION
    access_key = var.AWS_ACCESS_KEY
    secret_key = var.AWS_SECRET_KEY
}

# Refer to existing resources

# data "type of resource" "local name of resource that already exists"
data "aws_vpc" "c21-vpc" {
    id = var.VPC_ID
}

# Describe resources


# Database Security group
# Connects SG to existing VPC
# Creates new security group
resource "aws_security_group" "db-sg" {
    name = "c21-william-museum-sg"
    vpc_id = data.aws_vpc.c21-vpc.id
}

# EC2 Security Group
resource "aws_security_group" "ec2-sg" {
    name = "c21-william-museum-ec2-sg"
    vpc_id = data.aws_vpc.c21-vpc.id
}
# Inbound access rule
resource "aws_vpc_security_group_ingress_rule" "ec2-ssh" {
  security_group_id = aws_security_group.ec2-sg.id
  cidr_ipv4         = "0.0.0.0/0"  
  from_port         = 22
  ip_protocol       = "tcp"
  to_port           = 22
}
# Outbound access rule
resource "aws_vpc_security_group_egress_rule" "ec2-all-outbound" {
  security_group_id = aws_security_group.ec2-sg.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"  
}

# Inbound access rule
resource "aws_vpc_security_group_ingress_rule" "db-sg-inbound-postgres" {
  security_group_id = aws_security_group.db-sg.id
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 5432
  ip_protocol       = "tcp"
  to_port           = 5432
}

resource "aws_instance" "museum-ec2" {
  ami           = "ami-0c76bd4bd302b30ec"  # Amazon Linux 2023 in eu-west-2
  instance_type = "t2.nano"
  associate_public_ip_address = true
  key_name      = "c21-william-key-pair" 
  subnet_id = var.SUBNET_ID  
  vpc_security_group_ids = [aws_security_group.ec2-sg.id]

  tags = {
    Name = "c21-william-museum-ec2"
  }
}

# Database
resource "aws_db_instance" "museum-db" {
    allocated_storage            = 10
    db_name                      = "c21_william_museum_db"
    identifier                   = "c21-william-museum"
    engine                       = "postgres"
    engine_version               = "17.6"
    instance_class               = "db.t3.micro"
    publicly_accessible          = true
    performance_insights_enabled = false
    skip_final_snapshot          = true
    db_subnet_group_name         = "c21-public-subnet-group"
    vpc_security_group_ids       = [aws_security_group.db-sg.id]
    username                     = var.DB_USERNAME
    password                     = var.DB_PASSWORD
}