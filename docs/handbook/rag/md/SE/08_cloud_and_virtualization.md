---
course: SE
course_title: "Software Engineering (CS 308)"
title: "8 — Cloud Computing and Virtualization (Week 10)"
language: tr
source: SE/08_cloud_and_virtualization.md
covers:
  - "Cloud computing nedir; NIST tanımı, service modelleri (IaaS/PaaS/SaaS)"
  - "Neden virtualization: hypervisor, VM; Type 1 vs Type 2"
  - "Üç diyagram: local VM → cloud services katmanı → Docker/container eklenmiş cloud"
  - "Cloud servisleri: backup, load balancing, auto-scaling, API ile erişim (boto3 örneği)"
sections:
  - {line: 32, title: "8.1 What is Cloud Computing?"}
  - {line: 53, title: "8.2 Why Virtualization?"}
  - {line: 69, title: "8.3 Basic Virtual Machine Architecture (local)"}
  - {line: 80, title: "8.4 With Cloud Services Layer"}
  - {line: 109, title: "8.5 Docker and Container Integration"}
  - {line: 128, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 139, title: "Endüstride"}
  - {line: 147, title: "Kaynaklar"}
---

## 8 — Cloud Computing and Virtualization (Week 10)

**Bu bölümde:**

- Cloud computing nedir; NIST tanımı, service modelleri (IaaS/PaaS/SaaS)
- Neden virtualization: hypervisor, VM; Type 1 vs Type 2
- Üç diyagram: local VM → cloud services katmanı → Docker/container eklenmiş cloud
- Cloud servisleri: backup, load balancing, auto-scaling, API ile erişim (boto3 örneği)

### 8.1 What is Cloud Computing?

- **Cloud computing** refers to delivering computing services (servers, storage, databases, networking,
  software) **over the internet**.
- The user doesn't need to own or manage physical infrastructure — resources are remotely accessed and managed
  via the cloud.
- Örnekler: **Google Drive** (storage), **AWS EC2** (virtual server), **Netflix** (AWS cloud altyapısında
  çalışır).
- Resmî tanım NIST SP 800-145'tedir (Mell & Grance, 2011): paylaşılan, yapılandırılabilir kaynak havuzuna
  on-demand ağ erişimi; kaynaklar minimum yönetim eforuyla hızla verilip geri alınabilir. Model "five
  essential characteristics, three service models, and four deployment models"den oluşur:

| Grup | İçerik |
|---|---|
| **5 essential characteristics** | On-demand self-service, broad network access, resource pooling, rapid elasticity, measured service (kullandığın kadar öde) |
| **3 service models** | **IaaS** (VM/ağ/disk kiralarsın — EC2), **PaaS** (sadece kodunu/uygulamanı verirsin — Heroku, App Engine), **SaaS** (hazır yazılımı kullanırsın — Gmail, Google Drive) |
| **4 deployment models** | Private, community, public, hybrid cloud |

- Bunu şöyle düşün: IaaS = boş daire kiralamak (mobilyayı sen alırsın), PaaS = eşyalı daire, SaaS = otel odası.
  Yukarı çıktıkça daha az şeyi sen yönetirsin (bkz. shared responsibility, Bölüm 12).

### 8.2 Why Virtualization?

- **Virtualization is the foundation of cloud computing.**
- It allows physical hardware to be split into multiple **Virtual Machines (VMs)**. (Bir işlemcin var ama 10
  tane bilgisayarı besliyor kafası.)
- Each VM acts as if it has its **own CPU, RAM, and disk**.
- This abstraction is managed by **virtualization software (hypervisor)**.
- Örnek: kendi makinende VirtualBox ile Ubuntu çalıştırmak.

| | **Type 1 (bare-metal)** | **Type 2 (hosted)** |
|---|---|---|
| Nerede çalışır | Doğrudan donanımın üstünde (arada host OS yok) | Bir host OS'in üstünde, sıradan uygulama gibi |
| Örnek | VMware ESXi, Microsoft Hyper-V, Xen, KVM | VirtualBox, VMware Workstation, Parallels, UTM |
| Kullanım | Data center / cloud provider | Geliştirici laptop'u |
| Performans | Daha iyi (daha az katman) | Host OS overhead'i var |

### 8.3 Basic Virtual Machine Architecture (local)

![Local VM: Hardware → OS → Virtualization Software → VM](../../../SE/fig/cloud_vm_local.png)

- This is a **local VM setup**.
- The VM uses physical resources **indirectly**, via virtualization and OS layers (şekildeki kırmızı oklar:
  VM'in HDD, CPU çekirdekleri ve RAM'den pay alması).
- Hypervisors (virtualization software) in this model: VirtualBox, VMware, Hyper-V, Parallels, UTM.
- **Key note**: This is an example of a **Type 2 hypervisor**, where the hypervisor runs on top of the
  operating system.

### 8.4 With Cloud Services Layer

![VM artık cloud provider'ın veri merkezinde; üstte Cloud Services katmanı](../../../SE/fig/cloud_vm_cloud.png)

- This architecture is now part of a **cloud platform**.
- The VM is **no longer running on your local computer**. Instead, it's hosted on the data centers of a cloud
  provider (Amazon, Microsoft, Google).
- The entire setup — hardware, OS, hypervisor — is **managed by the cloud provider**.
- Şu özelliklerimiz var artık:
  - **Backup**: automatic VM snapshots,
  - **Load balancing**: distribute traffic across VMs,
  - **Auto-scaling**: create/destroy VMs based on demand,
  - **Access via API**: control VMs programmatically.
- Arrows point from **Cloud Services → VM** because these services manage and enhance the VM.

"Access via API" pratikte şöyle görünür — AWS'nin Python SDK'sı (boto3) ile EC2 instance'larını listelemek:

```python
import boto3

ec2 = boto3.client('ec2')
response = ec2.describe_instances()
print(response)
```

> Kaynak: [Managing Amazon EC2 instances — Boto3 documentation](https://docs.aws.amazon.com/boto3/latest/guide/ec2-example-managing-instances.html)
> — AWS SDK for Python (boto3). Aynı sayfada `ec2.start_instances(InstanceIds=[...])` /
> `ec2.stop_instances(...)` örnekleri de var (önce `DryRun=True` ile yetki kontrolü yapıyorlar).

### 8.5 Docker and Container Integration

![Cloud mimarisine Docker eklenmiş: Virtualization Software ve Docker yan yana, OS'in üstünde](../../../SE/fig/cloud_vm_docker.png)

- **Docker** is added to the cloud architecture, enabling **containerization alongside virtual machines**.
- Now the system supports both VMs and containers, offering flexible, **lightweight**, and fast deployment
  options in the cloud.

| | **Virtual Machine** | **Container (Docker)** |
|---|---|---|
| Neyi sanallaştırır | Donanımı (her VM'in kendi tam OS'i/kernel'i var) | İşletim sistemini (host kernel'i paylaşılır; sadece uygulama + bağımlılıkları paketlenir) |
| Boyut | GB'lar | Genelde MB'lar |
| Açılış süresi | Dakikalar / onlarca saniye | Saniyenin altı – birkaç saniye |
| İzolasyon | Güçlü (ayrı kernel) | Daha zayıf (namespace + cgroups ile süreç izolasyonu) |
| Tipik kullanım | Farklı OS'ler, güçlü izolasyon, legacy | Microservice'ler, CI/CD, "bende çalışıyordu" sorununu çözmek |

- Pratikte ikisi birlikte kullanılır: cloud'da kiraladığın VM'in (EC2) içinde Docker container'ları
  (veya Kubernetes pod'ları) koşar. Docker ve Kubernetes detayları Bölüm 10'da.

### Sık yapılan hatalar / sınav tuzakları

- **Type 1 vs Type 2**: VirtualBox/Parallels **Type 2** (OS üstünde); cloud provider'lar **Type 1** kullanır.
  Hyper-V teknik olarak Type 1'dir (Windows'u bile kendi üstünde bir "parent partition" olarak koşturur),
  notlarda Type 2 listesinde geçmesi lokal kullanım bağlamındandır.
- Container **VM değildir**: kendi kernel'i yok; Linux container'ı Windows/macOS'ta çalıştırmak için arka
  planda yine bir Linux VM gerekir (Docker Desktop bunu yapar).
- Cloud = "başkasının bilgisayarı" ama **API ile yönetilebilen** ve **elastik** olanı; sadece uzak sunucu
  kiralamak (klasik hosting) NIST tanımının tüm özelliklerini sağlamaz.
- Diyagramdaki ok yönü: Cloud Services → VM (servisler VM'i yönetir/zenginleştirir).

### Endüstride

- Data engineering'de cloud: object storage (S3, GCS, ADLS) + managed compute (EMR/Dataproc/Databricks,
  BigQuery/Snowflake gibi SaaS warehouse'lar). Auto-scaling sayesinde Spark cluster'ı iş bitince kapanır,
  maliyet düşer.
- Altyapıyı kodla yönetmek (Terraform, CloudFormation) ve SDK/CLI (boto3, `aws`, `gcloud`) "Access via API"nin
  günlük karşılığıdır.

### Kaynaklar

- Mell, P. & Grance, T. (2011). *The NIST Definition of Cloud Computing*, NIST Special Publication 800-145.
  [csrc.nist.gov/pubs/sp/800/145/final](https://csrc.nist.gov/pubs/sp/800/145/final)
- Sommerville, I. (2016). *Software Engineering*, 10th ed., Pearson — Chapter 17 (Distributed software
  engineering) ve Chapter 18 (Service-oriented software engineering).
- [Boto3 — Managing Amazon EC2 instances](https://docs.aws.amazon.com/boto3/latest/guide/ec2-example-managing-instances.html)
- [Docker — What is a container?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)
