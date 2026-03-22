from django.db import models


class Collaborateur(models.Model):
    id = models.AutoField(primary_key=True)
    email = models.TextField(unique=True)
    nom_prenom = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "collaborateur"
        managed = False

    def __str__(self):
        return self.email


class Dossier(models.Model):
    id = models.AutoField(primary_key=True)
    level1 = models.TextField(null=True, blank=True)
    level2 = models.TextField(null=True, blank=True)
    level3 = models.TextField(null=True, blank=True)
    level4 = models.TextField(null=True, blank=True)
    level5 = models.TextField(null=True, blank=True)
    level6 = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "dossier"
        managed = False
        unique_together = (
            ("level1", "level2", "level3", "level4", "level5", "level6"),
        )

    def __str__(self):
        return f"Dossier {self.id}"


from django.contrib.postgres.search import SearchVectorField

class Mail(models.Model):
    id = models.TextField(primary_key=True)
    contenu = models.TextField(null=True, blank=True)
    date = models.DateTimeField(null=True, blank=True)
    objet = models.TextField(null=True, blank=True)

    dossier = models.ForeignKey(
        Dossier,
        db_column="id_dossier",
        on_delete=models.DO_NOTHING,
        null=True,
        blank=True
    )

    # 🔥 AJOUT IMPORTANT
    search_vector = SearchVectorField(null=True)

    class Meta:
        db_table = "mail"
        managed = False

class Echange(models.Model):
    id = models.AutoField(primary_key=True)
    mail = models.ForeignKey(
        Mail,
        db_column="id_mail",
        on_delete=models.DO_NOTHING,
        related_name="echanges",
    )
    envoyeur = models.ForeignKey(
        Collaborateur,
        db_column="id_envoyeur",
        on_delete=models.DO_NOTHING,
        related_name="echanges_envoyes",
    )
    recepteur = models.ForeignKey(
        Collaborateur,
        db_column="id_recepteur",
        on_delete=models.DO_NOTHING,
        related_name="echanges_recus",
    )

    class Meta:
        db_table = "echange"
        managed = False

    def __str__(self):
        return f"{self.envoyeur_id} -> {self.recepteur_id}"


class Reponse(models.Model):
    id = models.AutoField(primary_key=True)
    mail = models.ForeignKey(
        Mail,
        db_column="id_mail",
        on_delete=models.DO_NOTHING,
        related_name="reponses_source",
    )
    reponse = models.ForeignKey(
        Mail,
        db_column="id_reponse",
        on_delete=models.DO_NOTHING,
        related_name="reponses_cible",
    )

    class Meta:
        db_table = "reponse"
        managed = False


class Copie(models.Model):
    id = models.AutoField(primary_key=True)
    email = models.ForeignKey(
        Mail,
        db_column="id_email",
        on_delete=models.DO_NOTHING,
        related_name="copies",
    )
    cc = models.ForeignKey(
        Collaborateur,
        db_column="id_cc",
        on_delete=models.DO_NOTHING,
        null=True,
        blank=True,
        related_name="copies_cc",
    )
    bcc = models.ForeignKey(
        Collaborateur,
        db_column="id_bcc",
        on_delete=models.DO_NOTHING,
        null=True,
        blank=True,
        related_name="copies_bcc",
    )

    class Meta:
        db_table = "copie"
        managed = False