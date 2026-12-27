# Put OmniCrops online with Azure for Students

You get a public address with HTTPS, for example `https://omnicrops.centralindia.cloudapp.azure.com`. No domain and no credit card are needed. It takes about 30 minutes.

**Before you start:** the project must be on GitHub as a public repository and the release `v1.0` must have the files `omninet_lg.onnx` and `model_info.json`.

## 1. Open your student account

Sign in at https://azure.microsoft.com/free/students/ and then open https://portal.azure.com.

## 2. Create the server

Search for **Virtual machines**, press **Create** and then **Virtual machine**. Fill in:

| Field | Value |
|---|---|
| Subscription | Azure for Students |
| Resource group | Create new: `omnicrops` |
| Virtual machine name | `omnicrops` |
| Region | Central India. If it is not allowed choose another region near you |
| Availability options | No infrastructure redundancy required |
| Image | Ubuntu Server 24.04 LTS, x64 |
| Size | **B2als_v2** (2 processors, 4 GB). B2s is fine too. Do not take B1s, 1 GB is too small |
| Authentication type | SSH public key |
| Username | `azureuser` |
| Key pair name | `omnicrops_key` |
| Public inbound ports | Allow: **SSH (22), HTTP (80), HTTPS (443)** |

On the page **Disks** choose **Standard SSD**. Press **Review + create**, look at the price and press **Create**. Then press **Download private key and create resource**. Keep the file `omnicrops_key.pem` safe.

## 3. Give the server a name

1. Press **Go to resource**.
2. On **Overview** press the link next to **DNS name** (*Not configured*).
3. Write a name under **DNS name label**, for example `omnicrops`. Press **Save**.
4. Your address is now `omnicrops.centralindia.cloudapp.azure.com`. If the name is taken choose another one.

## 4. Connect

In a terminal on your laptop:

```bash
chmod 400 ~/Downloads/omnicrops_key.pem
ssh -i ~/Downloads/omnicrops_key.pem azureuser@omnicrops.centralindia.cloudapp.azure.com
```

Answer `yes` to the first question.

## 5. Install the site

On the server:

```bash
git clone https://github.com/nafeesalmahadi/omnicrops-web.git
cd omnicrops-web
bash deploy/azure.sh omnicrops.centralindia.cloudapp.azure.com
```

The script installs Docker, downloads the model, writes a secret key, starts the site and gets the HTTPS certificate. At the end it prints your address.

Then make your admin account:

```bash
sudo docker compose exec web python manage.py createsuperuser
```

## 6. Check it

Open the address on your phone. Go to **Check a leaf** and press a sample photo. Put the address into `README.md` and into the paper.

## Update the site later

```bash
cd ~/omnicrops-web
git pull
bash deploy/azure.sh
```

## Cost

- Azure for Students gives a credit of 100 US dollars for 12 months.
- This server costs about 18 US dollars a month in Central India. The disk and the IP address cost a few dollars more. So the credit lasts for about four months of running day and night.
- See what is left in the portal under **Cost Management**.
- **Save credit:** press **Stop** on the page of the virtual machine when nobody needs the site. Press **Start** before the review. The name stays the same.
- If the credit ends the site goes offline. So start the server when you submit the paper and not much earlier.

## If something does not work

| Problem | What to do |
|---|---|
| The size is not available | Choose another region or the size B2s |
| `Permission denied (publickey)` | Check the path of the `.pem` file and the user name `azureuser` |
| The script says "does not answer yet" | In Azure open **Networking** of the server and allow the ports 80 and 443. Run the script again |
| `Could not download omninet_lg.onnx` | The repository or the release is private, or the release is not called `v1.0`. See `model/MODEL_URL.txt` |
| See what the site is doing | `sudo docker compose logs --tail 50` |
| Backup of photos and database | `sudo docker compose cp web:/data ./backup` |
