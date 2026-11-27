resource "db_instance" "primary" { size = "large" }
resource "db_instance" "standby" { size = "large"  role = "warm-standby" }
resource "disk" "staging_old" { size_gb = 500  attached_to = "" }
